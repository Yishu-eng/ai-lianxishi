package com.ai.lianxishi.controller;

import com.ai.lianxishi.common.RequireRole;
import com.ai.lianxishi.common.Result;
import com.ai.lianxishi.service.StatService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

@Tag(name = "统计分析", description = "知识点分布、错题分布、掌握度、热门题目、排行榜、总览")
@RestController
@RequestMapping("/api/stat")
public class StatController {

    @Autowired
    private StatService statService;

    @Operation(summary = "知识点题目分布（扇形/柱状图）")
    @GetMapping("/knowledge-distribution")
    public Result<?> knowledgeDistribution() { return Result.ok(statService.knowledgeDistribution()); }

    @Operation(summary = "错题分布（按知识点）")
    @GetMapping("/wrong-distribution")
    public Result<?> wrongDistribution() { return Result.ok(statService.wrongDistribution()); }

    @Operation(summary = "知识点掌握度")
    @GetMapping("/knowledge-mastery")
    public Result<?> knowledgeMastery() { return Result.ok(statService.knowledgeMastery()); }

    @Operation(summary = "热门题目推荐")
    @GetMapping("/hot-questions")
    public Result<?> hotQuestions(@RequestParam(required = false) Integer limit) {
        return Result.ok(statService.hotQuestions(limit));
    }

    @Operation(summary = "考试排行榜")
    @GetMapping("/ranking")
    public Result<?> ranking(@RequestParam(required = false) Integer limit) {
        return Result.ok(statService.ranking(limit));
    }

    @Operation(summary = "数据总览")
    @GetMapping("/overview")
    public Result<?> overview() { return Result.ok(statService.overview()); }

    @Operation(summary = "成绩趋势")
    @GetMapping("/score-trend")
    public Result<?> scoreTrend() { return Result.ok(statService.scoreTrend()); }
}
