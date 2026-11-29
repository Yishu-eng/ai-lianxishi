package com.ai.lianxishi;

import org.mybatis.spring.annotation.MapperScan;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
@MapperScan("com.ai.lianxishi.mapper")
public class AiLianxishiApplication {
    public static void main(String[] args) {
        SpringApplication.run(AiLianxishiApplication.class, args);
    }
}
