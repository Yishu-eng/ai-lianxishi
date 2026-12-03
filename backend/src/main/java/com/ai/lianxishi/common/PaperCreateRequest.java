package com.ai.lianxishi.common;

import lombok.Data;

import java.util.List;

/** 手工组卷请求：题目列表 + 每题分值，总分由 service 严格校验 */
@Data
public class PaperCreateRequest {
    private String name;
    private Integer totalScore;
    private List<Item> items;

    @Data
    public static class Item {
        private Long questionId;
        private Integer score;
    }
}
