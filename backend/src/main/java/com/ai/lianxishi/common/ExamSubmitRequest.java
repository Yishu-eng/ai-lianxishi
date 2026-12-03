package com.ai.lianxishi.common;

import lombok.Data;

import java.util.List;

/** 交卷请求：考试记录ID + 逐题作答 */
@Data
public class ExamSubmitRequest {
    private Long recordId;
    private List<AnswerItem> answers;

    @Data
    public static class AnswerItem {
        private Long questionId;
        private String studentAnswer;
    }
}
