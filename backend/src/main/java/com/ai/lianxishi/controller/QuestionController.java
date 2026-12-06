package com.ai.lianxishi.controller;

import com.ai.lianxishi.common.QuestionQuery;
import com.ai.lianxishi.common.Result;
import com.ai.lianxishi.entity.Question;
import com.ai.lianxishi.service.QuestionService;
import com.baomidou.mybatisplus.core.metadata.IPage;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

@Tag(name = "题目管理", description = "题目分页查询与维护接口")
@RestController
@RequestMapping("/api/question")
public class QuestionController {

    private final QuestionService questionService;

    public QuestionController(QuestionService questionService) {
        this.questionService = questionService;
    }

    @Operation(summary = "多条件分页查询题目")
    @GetMapping("/list")
    public Result<IPage<Question>> list(QuestionQuery query) {
        return Result.ok(questionService.queryQuestions(query));
    }

    @Operation(summary = "新增题目")
    @PostMapping
    public Result<Long> create(@RequestBody Question question) {
        return Result.ok(questionService.createQuestion(question));
    }

    @Operation(summary = "修改题目")
    @PutMapping("/{id}")
    public Result<Void> update(@PathVariable Long id, @RequestBody Question question) {
        try {
            question.setId(id);
            questionService.updateQuestion(question);
            return Result.ok();
        } catch (IllegalArgumentException e) {
            return Result.fail(e.getMessage());
        }
    }

    @Operation(summary = "删除题目")
    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        questionService.deleteQuestion(id);
        return Result.ok();
    }
}
