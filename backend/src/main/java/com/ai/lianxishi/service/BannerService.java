package com.ai.lianxishi.service;

import com.ai.lianxishi.entity.Banner;
import com.baomidou.mybatisplus.extension.service.IService;

import java.util.List;

public interface BannerService extends IService<Banner> {
    List<Banner> listActiveBanners();
}
