package com.ai.lianxishi.common;

import lombok.Data;

/** 按比例随机抽题请求：ratio 为难度权重（简单/中等/困难） */
@Data
public class PaperRandomRequest {
    private String name;
    private Integer totalScore;
    private Integer count;
    /** 难度1-简单权重，默认5 */
    private Integer easyRatio = 5;
    /** 难度2-中等权重，默认3 */
    private Integer mediumRatio = 3;
    /** 难度3-困难权重，默认2 */
    private Integer hardRatio = 2;
}
