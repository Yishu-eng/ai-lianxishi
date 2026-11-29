package com.ai.lianxishi.service.impl;

import com.ai.lianxishi.entity.Banner;
import com.ai.lianxishi.mapper.BannerMapper;
import com.ai.lianxishi.service.BannerService;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
public class BannerServiceImpl extends ServiceImpl<BannerMapper, Banner> implements BannerService {

    @Override
    public List<Banner> listActiveBanners() {
        LambdaQueryWrapper<Banner> wrapper = new LambdaQueryWrapper<>();
        wrapper.eq(Banner::getStatus, 0)
               .orderByDesc(Banner::getCreateTime);
        return baseMapper.selectList(wrapper);
    }
}
