package com.ai.lianxishi.config;

import com.ai.lianxishi.common.BizException;
import com.ai.lianxishi.common.Result;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/** 把 service 层的业务校验异常统一转成 Result，controller 不需要写 try-catch */
@RestControllerAdvice
public class GlobalExceptionHandler {

    @ExceptionHandler(BizException.class)
    public Result<Void> handleBiz(BizException e) {
        return Result.fail(e.getMessage());
    }
}
