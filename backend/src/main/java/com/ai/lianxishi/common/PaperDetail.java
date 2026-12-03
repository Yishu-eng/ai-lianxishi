package com.ai.lianxishi.common;

import lombok.Data;

import java.util.ArrayList;
import java.util.List;

/** 试卷详情：试卷头 + 按顺序排列的题目及每题分值 */
@Data
public class PaperDetail {
    private Long id;
    private String name;
    private Integer totalScore;
    private Integer questionCount;
    private Integer status;
    private List<PaperQuestionVO> questions = new ArrayList<>();

    @Data
    public static class PaperQuestionVO {
        private Long questionId;
        private Integer sortOrder;
        private Integer score;
        private String title;
        private Integer type;
        private Integer difficulty;
        private String optionsJson;
        private String answer;
        private String analysis;
    }
}
