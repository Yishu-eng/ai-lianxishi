package com.ai.lianxishi.common;

import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

/**
 * 角色权限注解。标在 controller 方法上，拦截器据此校验。
 * role: teacher-仅老师 student-仅学生 any-登录即可
 */
@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface RequireRole {
    String value() default "any";
}
