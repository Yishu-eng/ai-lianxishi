package com.ai.lianxishi.controller;

import com.ai.lianxishi.common.PaperCreateRequest;
import com.ai.lianxishi.common.PaperDetail;
import com.ai.lianxishi.common.PaperRandomRequest;
import com.ai.lianxishi.common.Result;
import com.ai.lianxishi.entity.Paper;
import com.ai.lianxishi.service.PaperService;
import com.baomidou.mybatisplus.core.metadata.IPage;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.web.bind.annotation.*;

@Tag(name = "试卷管理", description = "手工组卷、按比例随机抽题、试卷查询与发布")
@RestController
@RequestMapping("/api/paper")
public class PaperController {

    private final PaperService paperService;

    public PaperController(PaperService paperService) {
        this.paperService = paperService;
    }

    @Operation(summary = "分页查询试卷")
    @GetMapping("/list")
    public Result<IPage<Paper>> list(@RequestParam(required = false) Integer pageNum,
                                     @RequestParam(required = false) Integer pageSize,
                                     @RequestParam(required = false) Integer status) {
        return Result.ok(paperService.queryPapers(pageNum, pageSize, status));
    }

    @Operation(summary = "查询试卷详情（含题目）")
    @GetMapping("/{id}")
    public Result<PaperDetail> detail(@PathVariable Long id) {
        return Result.ok(paperService.getDetail(id));
    }

    @Operation(summary = "手工组卷（严格总分校验）")
    @PostMapping("/manual")
    public Result<Long> manual(@RequestBody PaperCreateRequest request) {
        return Result.ok(paperService.createManual(request));
    }

    @Operation(summary = "按比例随机抽题组卷")
    @PostMapping("/random")
    public Result<Long> random(@RequestBody PaperRandomRequest request) {
        return Result.ok(paperService.createRandom(request));
    }

    @Operation(summary = "发布试卷")
    @PutMapping("/{id}/publish")
    public Result<Void> publish(@PathVariable Long id) {
        paperService.publish(id);
        return Result.ok();
    }

    @Operation(summary = "删除试卷")
    @DeleteMapping("/{id}")
    public Result<Void> delete(@PathVariable Long id) {
        paperService.deletePaper(id);
        return Result.ok();
    }
}
