package com.ai.lianxishi.service;

import com.ai.lianxishi.common.ExamResult;
import com.ai.lianxishi.common.ExamStartRequest;
import com.ai.lianxishi.common.ExamSubmitRequest;
import com.ai.lianxishi.entity.ExamRecord;
import com.baomidou.mybatisplus.core.metadata.IPage;

public interface ExamService {
    /** 开始考试：校验试卷已发布、同一考生不可重复开考，返回考试记录ID */
    Long startExam(ExamStartRequest request);

    /** 分页查询考试记录 */
    IPage<ExamRecord> queryRecords(Integer pageNum, Integer pageSize, String studentName, Integer status);

    /** 查询单条考试记录 */
    ExamRecord getRecord(Long recordId);

    /** 交卷并自动判卷：客观题精确匹配，主观题按关键词规则评分，事务写入 */
    ExamResult submitExam(ExamSubmitRequest request);
}
