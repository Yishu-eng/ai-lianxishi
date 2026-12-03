package com.ai.lianxishi.service;

import com.ai.lianxishi.common.PaperCreateRequest;
import com.ai.lianxishi.common.PaperDetail;
import com.ai.lianxishi.common.PaperRandomRequest;
import com.ai.lianxishi.entity.Paper;
import com.baomidou.mybatisplus.core.metadata.IPage;

public interface PaperService {
    /** 分页查询试卷，status=null 表示不限状态 */
    IPage<Paper> queryPapers(Integer pageNum, Integer pageSize, Integer status);

    /** 试卷详情（含题目列表） */
    PaperDetail getDetail(Long paperId);

    /** 手工组卷：校验题目不重复、每题分值合法、总分与设定值精确一致 */
    Long createManual(PaperCreateRequest request);

    /** 按比例随机抽题：不重复，总分精确等于设定值（全程整数运算） */
    Long createRandom(PaperRandomRequest request);

    /** 发布试卷（草稿 -> 发布） */
    void publish(Long paperId);

    /** 删除试卷及组卷明细 */
    void deletePaper(Long paperId);
}
