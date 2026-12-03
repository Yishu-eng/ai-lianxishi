package com.ai.lianxishi.common;

/** 业务校验异常：由 service 层抛出，全局异常处理器转成统一返回体 */
public class BizException extends RuntimeException {
    public BizException(String message) {
        super(message);
    }
}
