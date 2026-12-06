package com.ai.lianxishi.service.impl;

import com.ai.lianxishi.common.BizException;
import com.ai.lianxishi.common.LoginRequest;
import com.ai.lianxishi.common.LoginUser;
import com.ai.lianxishi.entity.SysUser;
import com.ai.lianxishi.mapper.SysUserMapper;
import com.ai.lianxishi.service.AuthService;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Duration;
import java.util.UUID;

/** 认证服务：密码用 SHA-256(用户名+密码) 存哈希，token 存 Redis 12 小时 */
@Service
public class AuthServiceImpl implements AuthService {

    private static final String TOKEN_PREFIX = "auth:token:";
    private static final Duration TOKEN_TTL = Duration.ofHours(12);

    @Autowired
    private SysUserMapper userMapper;

    @Autowired
    private StringRedisTemplate redis;

    @Override
    public LoginUser login(LoginRequest request) {
        if (request == null || request.getUsername() == null || request.getPassword() == null) {
            throw new BizException("用户名或密码不能为空");
        }
        SysUser user = userMapper.selectOne(new LambdaQueryWrapper<SysUser>()
                .eq(SysUser::getUsername, request.getUsername())
                .eq(SysUser::getIsDeleted, 0)
                .last("limit 1"));
        if (user == null) {
            throw new BizException("用户不存在");
        }
        if (user.getStatus() != null && user.getStatus() == 0) {
            throw new BizException("账号已被禁用");
        }
        if (!hash(request.getUsername(), request.getPassword()).equals(user.getPasswordHash())) {
            throw new BizException("密码错误");
        }
        String token = UUID.randomUUID().toString().replace("-", "");
        LoginUser lu = toLoginUser(user);
        lu.setToken(token);
        redis.opsForValue().set(TOKEN_PREFIX + token, toJson(lu), TOKEN_TTL);
        return lu;
    }

    @Override
    public LoginUser getUserByToken(String token) {
        if (token == null || token.isBlank()) return null;
        String json = redis.opsForValue().get(TOKEN_PREFIX + token);
        if (json == null) return null;
        // 续期
        redis.expire(TOKEN_PREFIX + token, TOKEN_TTL);
        return fromJson(json);
    }

    @Override
    public void logout(String token) {
        if (token != null) redis.delete(TOKEN_PREFIX + token);
    }

    private LoginUser toLoginUser(SysUser u) {
        LoginUser lu = new LoginUser();
        lu.setId(u.getId());
        lu.setUsername(u.getUsername());
        lu.setRealName(u.getRealName());
        lu.setRole(u.getRole());
        lu.setStudentNo(u.getStudentNo());
        lu.setClassName(u.getClassName());
        return lu;
    }

    /** 简单哈希：SHA-256(用户名 + ':' + 密码)，避免明文 */
    private String hash(String username, String password) {
        try {
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            byte[] bytes = md.digest((username + ":" + password).getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder();
            for (byte b : bytes) sb.append(String.format("%02x", b));
            return sb.toString();
        } catch (Exception e) {
            throw new BizException("密码处理失败");
        }
    }

    /** 用 Jackson 序列化（配置见 RedisCacheConfig，这里手写避免循环依赖） */
    private String toJson(LoginUser lu) {
        return com.ai.lianxishi.util.JsonUtil.toJson(lu);
    }

    private LoginUser fromJson(String json) {
        return com.ai.lianxishi.util.JsonUtil.fromJson(json, LoginUser.class);
    }
}
