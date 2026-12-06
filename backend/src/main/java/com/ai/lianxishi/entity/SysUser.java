package com.ai.lianxishi.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import com.baomidou.mybatisplus.annotation.TableField;
import lombok.Data;

import java.io.Serializable;
import java.time.LocalDateTime;

/**
 * 系统用户：学生端 / 老师端共用一个账号体系，用 role 区分权限。
 */
@Data
@TableName("sys_user")
public class SysUser implements Serializable {

    @TableId(value = "id", type = IdType.AUTO)
    private Long id;

    /** 登录账号 */
    private String username;

    /** 密码哈希（SHA-256 + 用户名盐值，不存明文） */
    private String passwordHash;

    /** 真实姓名 */
    private String realName;

    /** 角色 student-学生 teacher-老师 */
    private String role;

    /** 学号（学生） */
    private String studentNo;

    /** 班级 */
    private String className;

    /** 1-启用 0-禁用 */
    private Integer status;

    /** 逻辑删除 0-正常 1-删除 */
    private Integer isDeleted;

    private LocalDateTime createTime;

    @TableField(exist = false)
    private String token;
}
