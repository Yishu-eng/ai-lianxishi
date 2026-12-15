import request from './request'

// 认证
export const login = data => request.post('/auth/login', data)
export const logout = () => request.post('/auth/logout')
export const getMe = () => request.get('/auth/me')

// 题目
export const questionList = params => request.get('/question/list', { params })
export const createQuestion = data => request.post('/question', data)
export const updateQuestion = (id, data) => request.put('/question/' + id, data)
export const deleteQuestion = id => request.delete('/question/' + id)

// 分类
export const categoryTree = () => request.get('/category/tree')
export const createCategory = data => request.post('/category', data)
export const updateCategory = (id, data) => request.put('/category/' + id, data)
export const deleteCategory = id => request.delete('/category/' + id)

// 试卷
export const paperList = params => request.get('/paper/list', { params })
export const paperDetail = id => request.get('/paper/' + id)
export const createManualPaper = data => request.post('/paper/manual', data)
export const createRandomPaper = data => request.post('/paper/random', data)
export const publishPaper = id => request.put('/paper/' + id + '/publish')
export const deletePaper = id => request.delete('/paper/' + id)

// 考试
export const examRecords = params => request.get('/exam/records', { params })
export const examRecord = id => request.get('/exam/record/' + id)
export const startExam = data => request.post('/exam/start', data)
export const submitExam = data => request.post('/exam/submit', data)

// 统计
export const statOverview = () => request.get('/stat/overview')
export const statKnowledgeDistribution = () => request.get('/stat/knowledge-distribution')
export const statWrongDistribution = () => request.get('/stat/wrong-distribution')
export const statKnowledgeMastery = () => request.get('/stat/knowledge-mastery')
export const statHotQuestions = limit => request.get('/stat/hot-questions', { params: { limit } })
export const statRanking = (limit, period) => request.get('/stat/ranking', { params: { limit, period } })
export const statScoreTrend = () => request.get('/stat/score-trend')
export const statDifficultyAnalysis = () => request.get('/stat/difficulty-analysis')
export const statTypeAnalysis = () => request.get('/stat/type-analysis')
export const statWeakKnowledge = () => request.get('/stat/weak-knowledge')
export const statMasteryTrend = () => request.get('/stat/mastery-trend')
export const statRefresh = () => request.post('/stat/refresh')

// 错题本
export const wrongBookQuestions = params => request.get('/wrong-book/questions', { params })
export const wrongBookSummary = params => request.get('/wrong-book/summary', { params })
export const wrongBookDistribution = params => request.get('/wrong-book/distribution', { params })
export const wrongBookPriority = params => request.get('/wrong-book/priority', { params })

// 用户管理
export const userList = () => request.get('/user/list')

// 轮播图
export const bannerActive = () => request.get('/banner/active')
