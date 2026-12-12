const slider=get('split'), mask=document.createElement('div')
mask.id='mask'
figure.insertBefore(mask,get('first'))
mask.appendChild(get('first'))
const compare=document.querySelectorAll('[data-show]')
const zooms=document.querySelectorAll('[data-zoom]')
let posX=.5,posY=.5,zoom=1,grab=null
function pan(x,y){
  posX=Math.max(0,Math.min(1,x))
  posY=Math.max(0,Math.min(1,y))
  figure.style.setProperty('--x',100*posX+'%')
  figure.style.setProperty('--y',100*posY+'%')
}
function divide(value){
  slider.value=value
  const p=+slider.value
  figure.style.setProperty('--split',p+'%')
  figure.dataset.edge=String(p===0||p===100)
  compare.forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.show===p)))
}
function magnify(z){
  zoom=z
  if(z===1)pan(.5,.5)
  figure.style.setProperty('--z',String(z))
  figure.dataset.pan=String(z>1)
  zooms.forEach(b=>b.setAttribute('aria-pressed',String(+b.dataset.zoom===z)))
  get('help').textContent=z>1?
    'Drag the image to pan. Use Shift and the arrow keys to pan by keyboard. Use the edition buttons to compare the same detail.':
    'Drag across the shot or use the arrow keys to move the divider.'
}
slider.oninput=()=>divide(slider.value)
slider.addEventListener('pointerdown',e=>{
  if(zoom===1 || e.button!==0)return
  e.preventDefault()
  slider.focus({preventScroll:true})
  slider.setPointerCapture(e.pointerId)
  grab={x:e.clientX,y:e.clientY,a:posX,b:posY}
})
slider.addEventListener('pointermove',e=>{
  if(!grab||zoom===1)return
  pan(grab.a+(grab.x-e.clientX)/((zoom-1)*figure.clientWidth),
      grab.b+(grab.y-e.clientY)/((zoom-1)*figure.clientHeight))
})
slider.onlostpointercapture=()=>{grab=null}
slider.addEventListener('keydown',e=>{
  if(zoom===1||!e.shiftKey)return
  const d={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowDown:[0,1],ArrowUp:[0,-1]}[e.key]
  if(!d)return
  e.preventDefault()
  pan(posX+d[0]*.05,posY+d[1]*.05)
})
compare.forEach(b=>{b.onclick=()=>divide(b.dataset.show)})
zooms.forEach(b=>{b.onclick=()=>magnify(+b.dataset.zoom)})
divide(slider.value)
