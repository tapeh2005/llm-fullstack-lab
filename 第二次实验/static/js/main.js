// AI 学习问答助手 —— 前端逻辑（已完成填空）
// 本实验的核心：管理多轮对话历史、封装 API 调用、处理交互细节
// 三文件结构之三：页面行为全部写在 main.js，HTML 只负责结构

// ========== 0. localStorage key（扩展：持久化聊天记录） ==========
const STORAGE_KEY = 'ai_learning_chat_history_v1';

// ========== 1. 对话历史（多轮上下文的数据源） ==========
// 默认欢迎消息。页面加载时优先从 localStorage 恢复，否则使用这里。
function defaultHistory() {
    return [
        { role: 'assistant', content: '你好！我是 AI 学习问答助手，编程和课程相关的问题都可以问我～', time: new Date().toISOString() }
    ];
}

let chatHistory = defaultHistory();

// 发送状态：true 时表示正在等待 AI 回复，禁止重复发送
let sending = false;

// DOM 元素引用（页面加载完成后获取）
const chatBox = document.getElementById('chat');
const inputEl = document.getElementById('message');
const sendBtn = document.getElementById('sendBtn');
const clearBtn = document.getElementById('clearBtn');


// ========== 2. 工具函数 ==========

// 时间格式化：ISO 字符串或 Date → HH:MM:SS
function formatTime(iso) {
    const d = (iso instanceof Date) ? iso : new Date(iso);
    if (isNaN(d.getTime())) return '';
    const pad = n => String(n).padStart(2, '0');
    return `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`;
}

// 把 chatHistory 序列化存入 localStorage
function saveHistory() {
    try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(chatHistory));
    } catch (e) {
        // 存储异常（如隐私模式）静默忽略
        console.warn('localStorage 保存失败:', e);
    }
}

// 从 localStorage 恢复聊天历史，失败则返回 null
function loadHistory() {
    try {
        const raw = localStorage.getItem(STORAGE_KEY);
        if (!raw) return null;
        const arr = JSON.parse(raw);
        if (Array.isArray(arr) && arr.length > 0) return arr;
    } catch (e) {
        console.warn('localStorage 读取失败:', e);
    }
    return null;
}

// 追加一个气泡到聊天区，并返回这个气泡元素
// 第三个参数 time 可选（ISO 字符串或 Date），用于显示发送时间；不传则不显示时间（如 thinking）
function appendBubble(className, content, time) {
    const div = document.createElement('div');
    div.className = className;

    const textSpan = document.createElement('span');
    textSpan.className = 'msg-content';
    textSpan.textContent = content;
    div.appendChild(textSpan);

    if (time !== undefined && time !== null) {
        const timeSpan = document.createElement('span');
        timeSpan.className = 'msg-time';
        timeSpan.textContent = formatTime(time);
        div.appendChild(timeSpan);
    }

    chatBox.appendChild(div);
    return div;
}


// 聊天区自动滚动到底部（每次新消息后调用）
function scrollToBottom() {
    chatBox.scrollTop = chatBox.scrollHeight;
}


// 设置发送状态：禁用/恢复发送按钮与输入框
function setSending(flag) {
    sending = flag;
    sendBtn.disabled = flag;
    inputEl.disabled = flag;
}


// ========== 3. API 调用封装（任务2 核心） ==========

// 把完整对话历史发给后端 /api/chat，返回解析后的 JSON
function callChatAPI() {
    return fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: chatHistory.map(m => ({ role: m.role, content: m.content })) })
    }).then(response => response.json());
}
// ↑ 小调整：发给后端时剥离 time 字段，保持后端期望的原始格式


// ========== 4. 发送消息主流程 ==========

async function sendMessage() {
    const text = inputEl.value.trim();
    if (!text || sending) return;

    const now = new Date().toISOString();

    // （1）用户消息先上屏 + 入历史（带时间戳）
    appendBubble('msg user', text, now);
    chatHistory.push({ role: 'user', content: text, time: now });
    saveHistory();                  // 手动补强：用户消息一入历史就持久化，刷新不丢

    inputEl.value = '';

    // （2）显示"正在思考"提示气泡（收到响应后移除，不带时间）
    const thinking = appendBubble('msg thinking', 'AI 正在思考…');
    scrollToBottom();

    // （3）禁用发送，防止重复请求
    setSending(true);

    try {
        const data = await callChatAPI();
        thinking.remove();

        if (data.status === 'success') {
            const t = new Date().toISOString();
            appendBubble('msg ai', data.reply, t);
            chatHistory.push({ role: 'assistant', content: data.reply, time: t });
            saveHistory();              // ← 新增：AI 回复后持久化
        } else {
            const reason = data.message || data.error || '未知错误';
            appendBubble('msg error', '出错了：' + reason, new Date().toISOString());
        }
    } catch (err) {
        thinking.remove();
        appendBubble('msg error', '网络错误：' + err.message, new Date().toISOString());
    } finally {
        setSending(false);
        scrollToBottom();
    }
}


// ========== 5. 清空对话（纯前端，不发请求） ==========

function clearChat() {
    chatHistory = defaultHistory();
    chatBox.innerHTML = '';
    appendBubble('msg ai', chatHistory[0].content, chatHistory[0].time);
    try {
        localStorage.removeItem(STORAGE_KEY);   // ← 新增：同步清除本地存储
    } catch (e) { /* ignore */ }
}


// ========== 6. 事件绑定（页面加载后执行） ==========

// 初始化：优先从 localStorage 恢复，否则显示默认欢迎气泡
const saved = loadHistory();
if (saved) {
    chatHistory = saved;
    chatHistory.forEach(m => appendBubble('msg ' + m.role, m.content, m.time));
} else {
    appendBubble('msg ai', chatHistory[0].content, chatHistory[0].time);
}

// 点击"发送"按钮
sendBtn.addEventListener('click', sendMessage);

// 在输入框上按 Enter 键也能发送（Shift+Enter 不触发）
inputEl.addEventListener('keydown', function (e) {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
    }
});

// 点击"清空"按钮
clearBtn.addEventListener('click', clearChat);