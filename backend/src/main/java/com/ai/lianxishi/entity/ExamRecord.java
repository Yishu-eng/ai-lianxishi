package com.ai.lianxishi.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 考试记录：status 0-进行中 1-已提交 2-超时提交 */
@Data
@TableName("exam_record")
public class ExamRecord {
    @TableId(type = IdType.AUTO)
    private Long id;
    private Long paperId;
    private String examName;
    private String studentName;
    private LocalDateTime startTime;
    private LocalDateTime submitTime;
    private Integer durationMinutes;
    private Integer totalScore;
    private Integer objectiveScore;
    private Integer subjectiveScore;
    private String aiComment;
    private Integer status;
    private LocalDateTime createTime;
}
