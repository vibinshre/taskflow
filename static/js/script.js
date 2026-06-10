// ── Modals ──
function openModal(id){ document.getElementById(id).classList.add('active') }
function closeModal(id){ document.getElementById(id).classList.remove('active') }
document.addEventListener('keydown', e => {
  if(e.key==='Escape') document.querySelectorAll('.modal-overlay.active')
    .forEach(m => m.classList.remove('active'))
})

// ── Drag-and-Drop ──
let draggedId = null;
function drag(e){ draggedId = e.currentTarget.dataset.id; e.currentTarget.classList.add('dragging') }
document.addEventListener('dragend', () => {
  document.querySelectorAll('.task-card.dragging').forEach(c => c.classList.remove('dragging'))
  document.querySelectorAll('.kanban-col.drag-over').forEach(c => c.classList.remove('drag-over'))
})
function drop(e){
  e.preventDefault()
  const col = e.currentTarget
  const newStatus = col.dataset.status
  col.classList.remove('drag-over')
  if(!draggedId) return
  fetch('/task/'+draggedId+'/status', {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({status: newStatus})
  }).then(r => r.json()).then(d => { if(d.success) location.reload() })
}
document.querySelectorAll('.kanban-col').forEach(col => {
  col.addEventListener('dragover', e => { e.preventDefault(); col.classList.add('drag-over') })
  col.addEventListener('dragleave', () => col.classList.remove('drag-over'))
})

// ── Auto-dismiss alerts ──
setTimeout(() => {
  document.querySelectorAll('.alert').forEach(a => a.style.opacity='0')
}, 3500)
