package com.ai.lianxishi.controller;

import com.ai.lianxishi.entity.Banner;
import com.ai.lianxishi.service.BannerService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@Tag(name = "轮播图管理", description = "轮播图查询与管理接口")
@RestController
@RequestMapping("/api/banner")
public class BannerController {

    private final BannerService bannerService;

    public BannerController(BannerService bannerService) {
        this.bannerService = bannerService;
    }

    @Operation(summary = "查询激活状态的轮播图")
    @GetMapping("/active")
    public List<Banner> listActive() {
        return bannerService.listActiveBanners();
    }
}
