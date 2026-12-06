package com.ai.lianxishi.service.impl;

import com.ai.lianxishi.entity.QuestionCategory;
import com.ai.lianxishi.mapper.QuestionCategoryMapper;
import com.ai.lianxishi.service.QuestionCategoryService;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.extension.service.impl.ServiceImpl;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
public class QuestionCategoryServiceImpl extends ServiceImpl<QuestionCategoryMapper, QuestionCategory>
        implements QuestionCategoryService {

    private static final int MAX_DEPTH = 3;

    @Override
    public List<QuestionCategory> getTree() {
        // 一次性查出全部节点，在内存里组装树，避免递归查库产生 N+1 问题
        List<QuestionCategory> all = baseMapper.selectList(
                new LambdaQueryWrapper<QuestionCategory>()
                        .orderByAsc(QuestionCategory::getSortOrder)
                        .orderByAsc(QuestionCategory::getId));

        Map<Long, QuestionCategory> nodeMap = all.stream()
                .collect(Collectors.toMap(QuestionCategory::getId, Function.identity()));

        List<QuestionCategory> roots = new ArrayList<>();
        for (QuestionCategory node : all) {
            if (node.getParentId() == null || node.getParentId() == 0L) {
                roots.add(node);
            } else {
                QuestionCategory parent = nodeMap.get(node.getParentId());
                if (parent != null) {
                    parent.getChildren().add(node);
                }
            }
        }
        return roots;
    }

    @Override
    public Long createCategory(QuestionCategory category) {
        // 校验父节点存在，并计算层级不超过三级
        int depth = 1;
        Long parentId = category.getParentId();
        while (parentId != null && parentId != 0L) {
            QuestionCategory parent = baseMapper.selectById(parentId);
            if (parent == null) {
                throw new IllegalArgumentException("父分类不存在: " + parentId);
            }
            depth++;
            if (depth > MAX_DEPTH) {
                throw new IllegalArgumentException("分类层级不能超过 " + MAX_DEPTH + " 级");
            }
            parentId = parent.getParentId();
        }
        baseMapper.insert(category);
        return category.getId();
    }

    @Override
    public void updateCategory(QuestionCategory category) {
        if (category == null || category.getId() == null) {
            throw new IllegalArgumentException("分类ID不能为空");
        }
        QuestionCategory exist = baseMapper.selectById(category.getId());
        if (exist == null) {
            throw new IllegalArgumentException("分类不存在: " + category.getId());
        }
        // 防止把父节点设为自己，或把祖先设成自己的后代形成环
        int depth = 1;
        Long parentId = category.getParentId();
        while (parentId != null && parentId != 0L) {
            if (parentId.equals(category.getId())) {
                throw new IllegalArgumentException("不能将分类设置为自身或后代的子分类");
            }
            QuestionCategory parent = baseMapper.selectById(parentId);
            if (parent == null) {
                throw new IllegalArgumentException("父分类不存在: " + parentId);
            }
            depth++;
            if (depth > MAX_DEPTH) {
                throw new IllegalArgumentException("分类层级不能超过 " + MAX_DEPTH + " 级");
            }
            parentId = parent.getParentId();
        }
        category.setCreateTime(exist.getCreateTime());
        category.setIsDeleted(exist.getIsDeleted());
        baseMapper.updateById(category);
    }

    @Override
    public void deleteCategory(Long id) {
        // 存在子分类时不允许删除，避免出现孤儿节点
        Long childCount = baseMapper.selectCount(
                new LambdaQueryWrapper<QuestionCategory>().eq(QuestionCategory::getParentId, id));
        if (childCount != null && childCount > 0) {
            throw new IllegalStateException("该分类下存在子分类，请先删除子分类");
        }
        // TODO: 关联题目检查在题目模块完成后补充
        baseMapper.deleteById(id);
    }
}
