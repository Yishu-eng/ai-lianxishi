package com.ai.lianxishi.service;

import com.ai.lianxishi.common.LoginRequest;
import com.ai.lianxishi.common.LoginUser;

public interface AuthService {
    /** 登录，返回带 token 的用户信息 */
    LoginUser login(LoginRequest request);

    /** 根据 token 查当前用户，无效返回 null */
    LoginUser getUserByToken(String token);

    /** 退出登录 */
    void logout(String token);
}
