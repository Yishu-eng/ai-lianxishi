package com.ai.lianxishi.common;

import lombok.Data;

import java.util.ArrayList;
import java.util.List;

/** 判卷结果：总分 + 逐题明细 */
@Data
public class ExamResult {
    private Long recordId;
    private String studentName;
    private Integer totalScore;
    private Integer objectiveScore;
    private Integer subjectiveScore;
    private Boolean timeout;
    private Integer status;
    private List<AnswerResult> details = new ArrayList<>();

    @Data
    public static class AnswerResult {
        private Long questionId;
        private String studentAnswer;
        private String correctAnswer;
        private Integer type;
        private Boolean correct;
        private Integer score;
        private Integer maxScore;
        private String comment;
        /** 判卷引擎：ai / local */
        private String engine;
    }
}
