package com.ai.lianxishi.common;

import lombok.Data;
import java.io.Serializable;

/** 通用统计项：名称 + 数值（分布图、榜单通用） */
@Data
public class StatItem implements Serializable {
    private String name;
    private Integer value;
    private Double rate;

    public StatItem() {}
    public StatItem(String name, Integer value) {
        this.name = name;
        this.value = value;
    }
    public StatItem(String name, Integer value, Double rate) {
        this.name = name;
        this.value = value;
        this.rate = rate;
    }
}
