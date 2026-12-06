package com.ai.lianxishi.service;

import com.ai.lianxishi.entity.Banner;
import com.baomidou.mybatisplus.extension.service.IService;

import java.util.List;

public interface BannerService extends IService<Banner> {

    /** 查询激活状态的轮播图（走缓存） */
    List<Banner> listActiveBanners();

    /** 管理端查询全部轮播图（含禁用，不走缓存） */
    List<Banner> listAllBanners();

    /** 新增轮播图，并清除缓存 */
    Long createBanner(Banner banner);

    /** 更新轮播图，并清除缓存 */
    void updateBanner(Banner banner);

    /** 删除轮播图，并清除缓存 */
    void deleteBanner(Long id);
}
