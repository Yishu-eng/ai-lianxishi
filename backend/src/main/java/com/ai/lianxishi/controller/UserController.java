package com.ai.lianxishi.controller;

import com.ai.lianxishi.common.RequireRole;
import com.ai.lianxishi.common.Result;
import com.ai.lianxishi.entity.SysUser;
import com.ai.lianxishi.mapper.SysUserMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@Tag(name = "用户管理", description = "仅老师可访问的用户列表")
@RestController
@RequestMapping("/api/user")
public class UserController {

    @Autowired
    private SysUserMapper userMapper;

    @Operation(summary = "用户列表（仅老师）")
    @GetMapping("/list")
    @RequireRole("teacher")
    public Result<List<SysUser>> list() {
        List<SysUser> users = userMapper.selectList(new LambdaQueryWrapper<SysUser>()
                .eq(SysUser::getIsDeleted, 0)
                .orderByAsc(SysUser::getId));
        users.forEach(u -> u.setPasswordHash(null)); // 不返回密码哈希
        return Result.ok(users);
    }
}
