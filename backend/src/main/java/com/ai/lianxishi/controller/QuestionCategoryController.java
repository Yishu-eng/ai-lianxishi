package com.ai.lianxishi.controller;

import com.ai.lianxishi.common.Result;
import com.ai.lianxishi.entity.QuestionCategory;
import com.ai.lianxishi.service.QuestionCategoryService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "题目分类管理", description = "三级分类树查询与维护接口")
@RestController
@RequestMapping("/api/category")
public class QuestionCategoryController {

    private final QuestionCategoryService categoryService;

    public QuestionCategoryController(QuestionCategoryService categoryService) {
        this.categoryService = categoryService;
    }

    @Operation(summary = "查询完整分类树")
    @GetMapping("/tree")
    public Result<List<QuestionCategory>> tree() {
        return Result.ok(categoryService.getTree());
    }

    @Operation(summary = "新增分类")
    @PostMapping
    public Result<Long> create(@RequestBody QuestionCategory category) {
        try {
            return Result.ok(categoryService.createCategory(category));
        } catch (IllegalArgumentException e) {
            return Result.fail(e.getMessage());
        }
    }

    @Operation(summary = "修改分类")
    @PutMapping("/{id}")
    public Result<Void> update(@PathVariable Long id, @RequestBody QuestionCategory category) {
        try {
            category.setId(id);
            categoryService.updateCategory(category);
            return Result.ok();
        } catch (IllegalArgumentException e) {
            return Result.fail(e.getMessage());
        }
    }

    @Operation(summary = "删除分类")
    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        try {
            categoryService.deleteCategory(id);
            return Result.ok();
        } catch (IllegalStateException e) {
            return Result.fail(e.getMessage());
        }
    }
}
