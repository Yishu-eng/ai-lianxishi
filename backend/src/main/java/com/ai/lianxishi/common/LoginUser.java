package com.ai.lianxishi.common;

import lombok.Data;

import java.io.Serializable;

/** 当前登录用户（返回给前端，不含密码） */
@Data
public class LoginUser implements Serializable {
    private Long id;
    private String username;
    private String realName;
    private String role;
    private String studentNo;
    private String className;
    private String token;
}
