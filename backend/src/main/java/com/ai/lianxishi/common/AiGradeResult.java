package com.ai.lianxishi.common;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

/**
 * AI 判卷结果：得分 + 评语 + 判卷引擎标识。
 * engine 取值：ai-大模型语义判卷 / local-本地语义判卷
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
public class AiGradeResult {
    /** 得分（0 ~ maxScore） */
    private Integer score;
    /** 是否判为完全正确 */
    private Boolean correct;
    /** AI 生成的评语 */
    private String comment;
    /** 判卷引擎：ai / local */
    private String engine;
}
