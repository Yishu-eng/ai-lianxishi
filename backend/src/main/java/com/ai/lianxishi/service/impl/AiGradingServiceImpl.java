package com.ai.lianxishi.service.impl;

import com.ai.lianxishi.common.AiGradeResult;
import com.ai.lianxishi.entity.Question;
import com.ai.lianxishi.service.AiGradingService;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.*;

/**
 * AI 判卷实现（双引擎）：
 * 1) 配置了 api-key：调用 OpenAI 兼容大模型（DeepSeek/通义等），按标准答案要点做语义评分并生成评语；
 * 2) 未配置或调用失败：自动降级为本地语义判卷（要点覆盖 + 中文 bigram 相似度），保证考试流程不中断。
 *
 * 使用 JDK17 原生 HttpClient，不引入任何第三方 HTTP 依赖。
 */
@Service
public class AiGradingServiceImpl implements AiGradingService {

    private static final Logger log = LoggerFactory.getLogger(AiGradingServiceImpl.class);
    private final ObjectMapper mapper = new ObjectMapper();

    @Value("${ai.grading.api-url:https://api.deepseek.com/v1}")
    private String apiUrl;
    @Value("${ai.grading.api-key:}")
    private String apiKey;
    @Value("${ai.grading.model:deepseek-chat}")
    private String model;
    @Value("${ai.grading.timeout-seconds:10}")
    private int timeoutSeconds;

    private final HttpClient httpClient = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(10))
            .build();

    @Override
    public String engineName() {
        return StringUtils.hasText(apiKey) ? "AI 大模型语义判卷" : "本地语义判卷";
    }

    @Override
    public AiGradeResult grade(Question question, String studentAnswer, int maxScore) {
        if (StringUtils.hasText(apiKey)) {
            try {
                AiGradeResult ai = gradeByLlm(question, studentAnswer, maxScore);
                if (ai != null) {
                    return ai;
                }
            } catch (Exception e) {
                // 大模型不可用（网络/额度/格式）时静默降级，绝不阻断交卷
                log.warn("AI 判卷调用失败，降级为本地语义判卷: {}", e.getMessage());
            }
        }
        return gradeLocally(question, studentAnswer, maxScore);
    }

    // ---------------- 引擎一：大模型语义判卷 ----------------

    private AiGradeResult gradeByLlm(Question question, String studentAnswer, int maxScore) throws Exception {
        String systemPrompt = "你是一位严谨的计算机课程阅卷老师。请依据标准答案要点对学生答案做语义判卷。"
                + "评分要客观：答对核心要点给分，答偏或遗漏相应扣分，不要因为表述不同而否定正确含义。"
                + "只返回 JSON，不要有其他文字。JSON 格式：{\"score\":整数,\"correct\":布尔,\"comment\":\"评语\"}。"
                + "score 必须在 0 到满分之间；comment 用中文，40字以内，指出得分依据。";

        String userPrompt = "题目：" + question.getTitle() + "\n"
                + "参考答案要点：" + question.getAnswer() + "\n"
                + (StringUtils.hasText(question.getAnalysis()) ? "解析：" + question.getAnalysis() + "\n" : "")
                + "学生答案：" + (StringUtils.hasText(studentAnswer) ? studentAnswer : "（未作答）") + "\n"
                + "本题满分：" + maxScore;

        Map<String, Object> reqBody = new LinkedHashMap<>();
        reqBody.put("model", model);
        reqBody.put("messages", Arrays.asList(
                Map.of("role", "system", "content", systemPrompt),
                Map.of("role", "user", "content", userPrompt)));
        reqBody.put("temperature", 0.1);
        reqBody.put("response_format", Map.of("type", "json_object"));
        String body = mapper.writeValueAsString(reqBody);

        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(apiUrl.replaceAll("/$", "") + "/chat/completions"))
                .timeout(Duration.ofSeconds(timeoutSeconds))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + apiKey)
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();

        HttpResponse<String> resp = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
        if (resp.statusCode() != 200) {
            log.warn("AI 判卷接口返回 HTTP {}", resp.statusCode());
            return null;
        }
        JsonNode root = mapper.readTree(resp.body());
        String content = root.path("choices").path(0).path("message").path("content").asText("");
        if (!StringUtils.hasText(content)) {
            return null;
        }
        // 去掉可能的代码块包裹
        content = content.replaceAll("^```(?:json)?\\s*", "").replaceAll("\\s*```$", "").trim();
        JsonNode grade = mapper.readTree(content);
        int score = Math.max(0, Math.min(maxScore, grade.path("score").asInt(0)));
        boolean correct = grade.path("correct").asBoolean(score == maxScore);
        String comment = grade.path("comment").asText("AI 语义判卷完成");
        return new AiGradeResult(score, correct, comment, "ai");
    }

    // ---------------- 引擎二：本地语义判卷（降级方案） ----------------

    private AiGradeResult gradeLocally(Question question, String studentAnswer, int maxScore) {
        if (!StringUtils.hasText(studentAnswer)) {
            return new AiGradeResult(0, false, "未作答，本题不得分", "local");
        }
        String[] points = splitKeywords(question.getAnswer());
        if (points.length == 0) {
            return new AiGradeResult(0, false, "标准答案未配置要点，无法判分", "local");
        }

        String std = normalize(question.getAnswer());
        String ans = normalize(studentAnswer);

        int hit = 0;
        List<String> hitList = new ArrayList<>();
        List<String> missList = new ArrayList<>();
        for (String p : points) {
            String np = normalize(p);
            // 三种命中方式：整句包含 / 同义词命中 / 要点覆盖率≥45%（识别「意思对但表述不同」）
            boolean matched = ans.contains(np) || synonymHit(ans, np)
                    || pointCoverage(ans, p) >= 0.45;
            if (matched) {
                hit++;
                hitList.add(p);
            } else {
                missList.add(p);
            }
        }

        // 要点覆盖率 70% + 全文语义相似度 30%，比纯关键词匹配更能识别「意思对但表述不同」
        double coverage = (double) hit / points.length;
        double similarity = bigramSimilarity(std, ans);
        double ratio = coverage * 0.7 + similarity * 0.3;
        int score = (int) Math.round(maxScore * ratio);
        score = Math.max(0, Math.min(maxScore, score));
        boolean correct = hit == points.length;

        String comment;
        if (correct) {
            comment = "要点全部命中，语义契合，判为正确（本地语义判卷）";
        } else if (hit > 0) {
            comment = "命中 " + hit + "/" + points.length + " 个要点，语义相似度 "
                    + (int) (similarity * 100) + "%；缺少：" + String.join("、", missList);
        } else {
            comment = "未命中标准答案要点，语义相似度 " + (int) (similarity * 100) + "%，建议复习相关知识点";
        }
        return new AiGradeResult(score, correct, comment, "local");
    }

    /** 常见术语同义词表：用于识别表述差异 */
    private static final Map<String, List<String>> SYNONYMS = new LinkedHashMap<>();
    static {
        SYNONYMS.put("面向对象", Arrays.asList("OO", "oop", "封装继承多态"));
        SYNONYMS.put("封装", Arrays.asList("encapsulation", "信息隐藏"));
        SYNONYMS.put("继承", Arrays.asList("inheritance", "复用"));
        SYNONYMS.put("多态", Arrays.asList("polymorphism", "重写", "重载"));
        SYNONYMS.put("数据库", Arrays.asList("DB", "database", "mysql"));
        SYNONYMS.put("索引", Arrays.asList("index", "b+树"));
        SYNONYMS.put("事务", Arrays.asList("transaction", "acid", "原子性一致性隔离性持久性"));
        SYNONYMS.put("缓存", Arrays.asList("cache", "redis"));
        SYNONYMS.put("时间复杂度", Arrays.asList("o(n)", "大o", "算法复杂度"));
        SYNONYMS.put("线程", Arrays.asList("thread", "并发"));
        SYNONYMS.put("主键", Arrays.asList("primary key", "primarykey"));
    }

    private boolean synonymHit(String answer, String point) {
        for (Map.Entry<String, List<String>> e : SYNONYMS.entrySet()) {
            if (point.contains(e.getKey()) || e.getKey().contains(point)) {
                for (String s : e.getValue()) {
                    if (answer.contains(normalize(s))) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /** 要点覆盖率：学生答案的 bigram 覆盖了多少要点自身的 bigram */
    private double pointCoverage(String answer, String point) {
        Set<String> pg = bigrams(normalize(point));
        if (pg.isEmpty()) {
            return 0.0;
        }
        Set<String> ag = bigrams(answer);
        int cover = 0;
        for (String g : pg) {
            if (ag.contains(g)) {
                cover++;
            }
        }
        return (double) cover / pg.size();
    }

    /** 中文 bigram Dice 相似度，衡量语义接近程度 */
    private double bigramSimilarity(String a, String b) {
        if (a.equals(b)) {
            return 1.0;
        }
        Set<String> ga = bigrams(a), gb = bigrams(b);
        if (ga.isEmpty() || gb.isEmpty()) {
            return 0.0;
        }
        int inter = 0;
        for (String g : ga) {
            if (gb.contains(g)) {
                inter++;
            }
        }
        return 2.0 * inter / (ga.size() + gb.size());
    }

    private Set<String> bigrams(String s) {
        Set<String> set = new HashSet<>();
        String cleaned = s.replaceAll("\\s+", "");
        for (int i = 0; i < cleaned.length() - 1; i++) {
            set.add(cleaned.substring(i, i + 2));
        }
        return set;
    }

    /** 归一化：去标点空白 + 转小写 */
    private static String normalize(String s) {
        return s == null ? "" : s.replaceAll("[\\p{Punct}\\p{Space}，。；：、（）【】“”‘’]+", "").toLowerCase();
    }

    private static String[] splitKeywords(String answer) {
        if (!StringUtils.hasText(answer)) {
            return new String[0];
        }
        String[] parts = answer.split("[,，|;；]");
        List<String> list = new ArrayList<>();
        for (String part : parts) {
            if (StringUtils.hasText(part.trim())) {
                list.add(part.trim());
            }
        }
        return list.toArray(new String[0]);
    }
}
