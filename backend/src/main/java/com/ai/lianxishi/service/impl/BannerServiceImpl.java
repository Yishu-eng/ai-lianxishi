package com.ai.lianxishi.service.impl;

import com.ai.lianxishi.entity.Banner;
import com.ai.lianxishi.mapper.BannerMapper;
import com.ai.lianxishi.service.BannerService;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.concurrent.TimeUnit;

@Service
public class BannerServiceImpl extends ServiceImpl<BannerMapper, Banner> implements BannerService {

    private static final String CACHE_KEY = "banner:active";
    private static final long CACHE_TTL_MINUTES = 10;

    private final RedisTemplate<String, Object> redisTemplate;

    public BannerServiceImpl(RedisTemplate<String, Object> redisTemplate) {
        this.redisTemplate = redisTemplate;
    }

    @SuppressWarnings("unchecked")
    @Override
    public List<Banner> listActiveBanners() {
        // 1. 先查缓存
        Object cached = redisTemplate.opsForValue().get(CACHE_KEY);
        if (cached instanceof List) {
            return (List<Banner>) cached;
        }

        // 2. 缓存未命中，查数据库
        LambdaQueryWrapper<Banner> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(Banner::getStatus, 0)
               .orderByDesc(Banner::getCreateTime);
        List<Banner> banners = baseMapper.selectList(wrapper);

        // 3. 回填缓存并设置过期时间，防止永久脏数据
        redisTemplate.opsForValue().set(CACHE_KEY, banners, CACHE_TTL_MINUTES, TimeUnit.MINUTES);
        return banners;
    }

    @Override
    public List<Banner> listAllBanners() {
        LambdaQueryWrapper<Banner> wrapper = new LambdaQueryWrapper<>();
        wrapper.orderByDesc(Banner::getCreateTime);
        return baseMapper.selectList(wrapper);
    }

    @Override
    public Long createBanner(Banner banner) {
        baseMapper.insert(banner);
        evictCache();
        return banner.getId();
    }

    @Override
    public void updateBanner(Banner banner) {
        baseMapper.updateById(banner);
        evictCache();
    }

    @Override
    public void deleteBanner(Long id) {
        baseMapper.deleteById(id);
        evictCache();
    }

    /** 写操作后主动失效缓存：下次查询会回源查库并回填，避免读到旧数据 */
    private void evictCache() {
        redisTemplate.delete(CACHE_KEY);
    }
}
