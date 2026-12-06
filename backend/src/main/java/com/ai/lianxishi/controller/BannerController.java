package com.ai.lianxishi.controller;

import com.ai.lianxishi.common.RequireRole;
import com.ai.lianxishi.common.Result;
import com.ai.lianxishi.entity.Banner;
import com.ai.lianxishi.service.BannerService;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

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
    public Result<List<Banner>> listActive() {
        return Result.ok(bannerService.listActiveBanners());
    }

    @Operation(summary = "管理端查询全部轮播图（含禁用）")
    @GetMapping("/list")
    @RequireRole("teacher")
    public Result<List<Banner>> listAll() {
        return Result.ok(bannerService.listAllBanners());
    }

    @Operation(summary = "新增轮播图")
    @PostMapping
    @RequireRole("teacher")
    public Result<Long> create(@RequestBody Banner banner) {
        return Result.ok(bannerService.createBanner(banner));
    }

    @Operation(summary = "更新轮播图")
    @PutMapping
    @RequireRole("teacher")
    public Result<Void> update(@RequestBody Banner banner) {
        bannerService.updateBanner(banner);
        return Result.ok();
    }

    @Operation(summary = "删除轮播图")
    @DeleteMapping("/{id}")
    @RequireRole("teacher")
    public Result<Void> delete(@PathVariable Long id) {
        bannerService.deleteBanner(id);
        return Result.ok();
    }
}
