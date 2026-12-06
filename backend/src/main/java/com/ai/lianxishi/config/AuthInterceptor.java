package com.ai.lianxishi.config;

import com.ai.lianxishi.common.LoginUser;
import com.ai.lianxishi.common.RequireRole;
import com.ai.lianxishi.common.UserContext;
import com.ai.lianxishi.service.AuthService;
import com.fasterxml.jackson.databind.ObjectMapper;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

/**
 * 登录鉴权拦截器：
 * - 方法没标 @RequireRole → 直接放行（保证老的 exam/paper/question 等接口和测试脚本不受影响）
 * - 标了 @RequireRole → 校验 token；teacher/student 精确匹配，any 只需登录
 */
@Component
public class AuthInterceptor implements HandlerInterceptor {

    @Autowired
    private AuthService authService;

    private final ObjectMapper mapper = new ObjectMapper();

    @Override
    public boolean preHandle(HttpServletRequest request, HttpServletResponse response, Object handler) throws Exception {
        if (!(handler instanceof HandlerMethod)) return true; // 静态资源等
        HandlerMethod hm = (HandlerMethod) handler;
        RequireRole ann = hm.getMethodAnnotation(RequireRole.class);
        if (ann == null) return true; // 未标注：公开接口，放行

        String token = request.getHeader("Authorization");
        if (token != null && token.startsWith("Bearer ")) {
            token = token.substring(7);
        }
        LoginUser user = authService.getUserByToken(token);
        String need = ann.value();
        if (user == null || (!"any".equals(need) && !need.equals(user.getRole()))) {
            response.setStatus(401);
            response.setContentType("application/json;charset=UTF-8");
            String msg = user == null ? "请先登录" : "无权限访问该资源";
            java.util.Map<String, Object> body = new java.util.HashMap<>();
            body.put("code", 401);
            body.put("message", msg);
            body.put("data", null);
            response.getWriter().write(mapper.writeValueAsString(body));
            return false;
        }
        UserContext.set(user);
        return true;
    }

    @Override
    public void afterCompletion(HttpServletRequest request, HttpServletResponse response, Object handler, Exception ex) {
        UserContext.clear();
    }
}
