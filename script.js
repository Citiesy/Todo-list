const taskForm = document.getElementById('taskForm');
const taskList = document.getElementById('taskList');
const emptyText = document.getElementById('emptyText');
const taskTemplate = document.getElementById('taskItemTemplate');
const tabButtons = document.querySelectorAll('.tab');

const API_BASE = '/api/tasks';

let tasks = [];
let activeFilter = 'all';

initialize();

for (const button of tabButtons) {
  button.addEventListener('click', () => {
    activeFilter = button.dataset.filter;
    for (const tab of tabButtons) {
      const selected = tab === button;
      tab.classList.toggle('active', selected);
      tab.setAttribute('aria-selected', String(selected));
    }
    renderTasks();
  });
}

taskForm.addEventListener('submit', async (event) => {
  event.preventDefault();

  const formData = new FormData(taskForm);
  const title = String(formData.get('title') || '').trim();
  const priority = Number(formData.get('priority') || 3);
  const type = String(formData.get('type') || 'short');
  const status = String(formData.get('status') || 'todo');

  if (!title) {
    return;
  }

  const task = {
    id: crypto.randomUUID(),
    title,
    priority,
    type,
    status,
    createdAt: Date.now(),
  };

  const response = await fetch(API_BASE, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(task),
  });

  if (!response.ok) {
    alert('添加任务失败，请稍后重试。');
    return;
  }

  tasks.unshift(task);
  taskForm.reset();
  document.getElementById('taskPriority').value = '3';
  document.getElementById('taskType').value = 'short';
  document.getElementById('taskStatus').value = 'todo';
  renderTasks();
});

async function initialize() {
  const response = await fetch(API_BASE);
  if (!response.ok) {
    alert('初始化任务失败，请检查后端是否已启动。');
    return;
  }

  tasks = await response.json();
  renderTasks();
}

function statusText(status) {
  if (status === 'todo') return '未开始';
  if (status === 'doing') return '进行中';
  if (status === 'done') return '已完成';
  return '未知';
}

function typeText(type) {
  return type === 'long' ? '长期任务' : '短期任务';
}

function renderTasks() {
  taskList.textContent = '';

  const filtered = tasks.filter((task) => activeFilter === 'all' || task.status === activeFilter);

  for (const task of filtered) {
    const item = taskTemplate.content.firstElementChild.cloneNode(true);

    item.querySelector('.task-title').textContent = task.title;
    item.querySelector('.priority').textContent = `重要程度：${task.priority}`;
    item.querySelector('.type').textContent = typeText(task.type);
    item.querySelector('.status').textContent = `状态：${statusText(task.status)}`;

    const statusSelect = item.querySelector('.status-select');
    statusSelect.value = task.status;
    statusSelect.addEventListener('change', async (event) => {
      const nextStatus = event.target.value;
      const response = await fetch(`${API_BASE}/${task.id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ status: nextStatus }),
      });

      if (!response.ok) {
        alert('更新状态失败。');
        event.target.value = task.status;
        return;
      }

      task.status = nextStatus;
      renderTasks();
    });

    const deleteBtn = item.querySelector('.delete-btn');
    deleteBtn.addEventListener('click', async () => {
      const response = await fetch(`${API_BASE}/${task.id}`, { method: 'DELETE' });
      if (!response.ok) {
        alert('删除任务失败。');
        return;
      }

      tasks = tasks.filter((current) => current.id !== task.id);
      renderTasks();
    });

    taskList.appendChild(item);
  }

  emptyText.hidden = filtered.length !== 0;
}
