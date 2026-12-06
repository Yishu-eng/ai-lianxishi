package com.ai.lianxishi.controller;

import com.ai.lianxishi.common.LoginRequest;
import com.ai.lianxishi.common.LoginUser;
import com.ai.lianxishi.common.RequireRole;
import com.ai.lianxishi.common.Result;
import com.ai.lianxishi.common.UserContext;
import com.ai.lianxishi.service.AuthService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

@Tag(name = "认证与权限", description = "登录、当前用户、退出；学生/老师角色区分")
@RestController
@RequestMapping("/api/auth")
public class AuthController {

    @Autowired
    private AuthService authService;

    @Operation(summary = "登录（返回 token 和角色）")
    @PostMapping("/login")
    public Result<LoginUser> login(@RequestBody LoginRequest request) {
        return Result.ok(authService.login(request));
    }

    @Operation(summary = "当前登录用户")
    @GetMapping("/me")
    @RequireRole("any")
    public Result<LoginUser> me(@RequestHeader(value = "Authorization", required = false) String token) {
        String t = token != null && token.startsWith("Bearer ") ? token.substring(7) : token;
        return Result.ok(authService.getUserByToken(t));
    }

    @Operation(summary = "退出登录")
    @PostMapping("/logout")
    public Result<Void> logout(@RequestHeader(value = "Authorization", required = false) String token) {
        String t = token != null && token.startsWith("Bearer ") ? token.substring(7) : token;
        authService.logout(t);
        return Result.ok();
    }
}
