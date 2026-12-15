package com.ai.lianxishi.controller;

import com.ai.lianxishi.common.RequireRole;
import com.ai.lianxishi.common.Result;
import com.ai.lianxishi.service.StatService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

@Tag(name = "统计分析", description = "知识点分布、错题分布、掌握度、热门题目、排行榜、总览")
@RestController
@RequestMapping("/api/stat")
public class StatController {

    @Autowired
    private StatService statService;

    @Operation(summary = "知识点题目分布（扇形/柱状图）")
    @GetMapping("/knowledge-distribution")
    public Result<?> knowledgeDistribution() { return Result.ok(statService.knowledgeDistribution()); }

    @Operation(summary = "错题分布（按知识点）")
    @GetMapping("/wrong-distribution")
    public Result<?> wrongDistribution() { return Result.ok(statService.wrongDistribution()); }

    @Operation(summary = "知识点掌握度")
    @GetMapping("/knowledge-mastery")
    public Result<?> knowledgeMastery() { return Result.ok(statService.knowledgeMastery()); }

    @Operation(summary = "热门题目推荐")
    @GetMapping("/hot-questions")
    public Result<?> hotQuestions(@RequestParam(required = false) Integer limit) {
        return Result.ok(statService.hotQuestions(limit));
    }

    @Operation(summary = "考试排行榜（支持 all/week/month）")
    @GetMapping("/ranking")
    public Result<?> ranking(@RequestParam(required = false) Integer limit,
                             @RequestParam(required = false) String period) {
        return Result.ok(statService.ranking(limit, period));
    }

    @Operation(summary = "数据总览")
    @GetMapping("/overview")
    public Result<?> overview() { return Result.ok(statService.overview()); }

    @Operation(summary = "成绩趋势")
    @GetMapping("/score-trend")
    public Result<?> scoreTrend() { return Result.ok(statService.scoreTrend()); }

    @Operation(summary = "难度维度分析（题目数+正确率）")
    @GetMapping("/difficulty-analysis")
    public Result<?> difficultyAnalysis() { return Result.ok(statService.difficultyAnalysis()); }

    @Operation(summary = "题型维度分析（题目数+正确率）")
    @GetMapping("/type-analysis")
    public Result<?> typeAnalysis() { return Result.ok(statService.typeAnalysis()); }

    @Operation(summary = "薄弱知识点诊断（正确率<60%）")
    @GetMapping("/weak-knowledge")
    public Result<?> weakKnowledge() { return Result.ok(statService.weakKnowledge()); }

    @Operation(summary = "知识点掌握趋势（前后半程正确率对比）")
    @GetMapping("/mastery-trend")
    public Result<?> masteryTrend() { return Result.ok(statService.masteryTrend()); }

    @Operation(summary = "刷新统计缓存（仅老师）")
    @RequireRole("teacher")
    @PostMapping("/refresh")
    public Result<?> refresh() { return Result.ok(statService.refresh()); }
}
