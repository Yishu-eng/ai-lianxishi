package com.ai.lianxishi.controller;

import com.ai.lianxishi.common.LoginUser;
import com.ai.lianxishi.common.RequireRole;
import com.ai.lianxishi.common.Result;
import com.ai.lianxishi.common.UserContext;
import com.ai.lianxishi.service.WrongBookService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.*;

/** 错题本：学生看自己的错题，老师可传 studentName 查看指定学生或全班 */
@Tag(name = "错题本", description = "个人错题分页、掌握状态、知识点分布")
@RestController
@RequestMapping("/api/wrong-book")
public class WrongBookController {

    @Autowired
    private WrongBookService wrongBookService;

    @Operation(summary = "错题分页列表（status: all/unmastered/mastered）")
    @RequireRole("any")
    @GetMapping("/questions")
    public Result<?> questions(@RequestParam(required = false) String studentName,
                               @RequestParam(required = false) String knowledge,
                               @RequestParam(required = false) String status,
                               @RequestParam(required = false) Integer difficulty,
                               @RequestParam(required = false) String keyword,
                               @RequestParam(required = false) Integer pageNum,
                               @RequestParam(required = false) Integer pageSize) {
        return Result.ok(wrongBookService.questions(resolveStudent(studentName), knowledge, status,
                difficulty, keyword, pageNum, pageSize));
    }

    @Operation(summary = "错题本概览")
    @RequireRole("any")
    @GetMapping("/summary")
    public Result<?> summary(@RequestParam(required = false) String studentName) {
        return Result.ok(wrongBookService.summary(resolveStudent(studentName)));
    }

    @Operation(summary = "个人错题知识点分布")
    @RequireRole("any")
    @GetMapping("/distribution")
    public Result<?> distribution(@RequestParam(required = false) String studentName) {
        return Result.ok(wrongBookService.distribution(resolveStudent(studentName)));
    }

    @Operation(summary = "复习优先级清单（未掌握/错得多/最近错的优先）")
    @RequireRole("any")
    @GetMapping("/priority")
    public Result<?> priority(@RequestParam(required = false) String studentName,
                              @RequestParam(required = false) Integer limit) {
        return Result.ok(wrongBookService.priority(resolveStudent(studentName), limit));
    }

    /** 学生只能看自己；老师不传学生姓名时看全班 */
    private String resolveStudent(String studentName) {
        LoginUser user = UserContext.get();
        if (user != null && "teacher".equals(user.getRole())) {
            return StringUtils.hasText(studentName) ? studentName.trim() : null;
        }
        return user == null ? studentName : user.getRealName();
    }
}
