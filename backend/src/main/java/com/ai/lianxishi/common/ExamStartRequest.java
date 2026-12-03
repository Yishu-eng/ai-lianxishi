package com.ai.lianxishi.common;

import lombok.Data;

/** 开始考试请求：考生（虚构测试数据）+ 要考的试卷 */
@Data
public class ExamStartRequest {
    private Long paperId;
    private String studentName;
    /** 可选，覆盖试卷默认限时（分钟） */
    private Integer durationMinutes;
}
