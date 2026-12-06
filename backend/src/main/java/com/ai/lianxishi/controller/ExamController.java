package com.ai.lianxishi.controller;

import com.ai.lianxishi.common.ExamResult;
import com.ai.lianxishi.common.ExamStartRequest;
import com.ai.lianxishi.common.ExamSubmitRequest;
import com.ai.lianxishi.common.Result;
import com.ai.lianxishi.entity.ExamRecord;
import com.ai.lianxishi.service.AiGradingService;
import com.ai.lianxishi.service.ExamService;
import com.baomidou.mybatisplus.core.metadata.IPage;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

@Tag(name = "考试与判卷", description = "开始考试、交卷自动判分、考试记录查询")
@RestController
@RequestMapping("/api/exam")
public class ExamController {

    private final ExamService examService;
    private final AiGradingService aiGradingService;

    public ExamController(ExamService examService, AiGradingService aiGradingService) {
        this.examService = examService;
        this.aiGradingService = aiGradingService;
    }

    @Operation(summary = "查询当前判卷引擎")
    @GetMapping("/grading-engine")
    public Result<String> gradingEngine() {
        return Result.ok(aiGradingService.engineName());
    }

    @Operation(summary = "开始考试")
    @PostMapping("/start")
    public Result<Long> start(@RequestBody ExamStartRequest request) {
        return Result.ok(examService.startExam(request));
    }

    @Operation(summary = "交卷并自动判卷")
    @PostMapping("/submit")
    public Result<ExamResult> submit(@RequestBody ExamSubmitRequest request) {
        return Result.ok(examService.submitExam(request));
    }

    @Operation(summary = "分页查询考试记录")
    @GetMapping("/records")
    public Result<IPage<ExamRecord>> records(@RequestParam(required = false) Integer pageNum,
                                             @RequestParam(required = false) Integer pageSize,
                                             @RequestParam(required = false) String studentName,
                                             @RequestParam(required = false) Integer status) {
        return Result.ok(examService.queryRecords(pageNum, pageSize, studentName, status));
    }

    @Operation(summary = "查询单条考试记录")
    @GetMapping("/record/{id}")
    public Result<ExamRecord> record(@PathVariable Long id) {
        return Result.ok(examService.getRecord(id));
    }
}
