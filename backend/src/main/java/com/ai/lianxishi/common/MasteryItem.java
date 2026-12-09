package com.ai.lianxishi.common;

import lombok.Data;
import java.io.Serializable;

/** 知识点掌握情况 */
@Data
public class MasteryItem implements Serializable {
    private String knowledge;
    private Integer total;      // 作答次数
    private Integer correct;    // 答对次数
    private Integer wrong;      // 答错次数
    private Integer mastery;    // 掌握度百分比 0-100
    private String lastTime;    // 最近作答时间
}
