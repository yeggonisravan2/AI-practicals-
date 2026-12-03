const $ = id => document.getElementById(id);
let currentChat = null, busy = false, chats = [];
const promptBox = $('prompt');
function toast(msg){const t=$('toast');t.textContent=msg;t.classList.add('show');setTimeout(()=>t.classList.remove('show'),2600)}
async function api(url, options={}){const r=await fetch(url,{headers:{'Content-Type':'application/json'},...options});const data=await r.json();if(!r.ok)throw new Error(data.error||'Request failed');return data}
function escapeHtml(s){return s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function renderMarkdown(text){if(window.marked){marked.setOptions({gfm:true,breaks:true});return marked.parse(text)}return escapeHtml(text).replace(/\n/g,'<br>')}
function decorate(root){root.querySelectorAll('pre code').forEach(el=>hljs.highlightElement(el))}
async function loadModels(){
 try{const data=await api('/api/models');const select=$('modelSelect');if(data.models?.length){select.innerHTML='';data.models.forEach(m=>{const o=document.createElement('option');o.value=m.id;o.textContent=m.name;select.appendChild(o)});if([...select.options].some(o=>o.value==='openrouter/auto'))select.value='openrouter/auto';$('apiStatus').innerHTML='<i></i> OpenRouter connected';$('apiStatus').classList.add('ok')}
 else{$('apiStatus').innerHTML='<i></i> API key not configured';if(data.error)toast(data.error)}
 }catch(e){$('apiStatus').innerHTML='<i></i> API connection unavailable'}
}
async function loadChats(){chats=await api('/api/chats');const list=$('chatList');list.innerHTML='';chats.forEach(c=>{const el=document.createElement('div');el.className='chat-item'+(c.id===currentChat?' active':'');el.innerHTML=`<span>◷</span><span class="chat-name">${escapeHtml(c.title)}</span><button title="Rename chat">···</button>`;el.addEventListener('click',e=>{if(e.target.tagName==='BUTTON'){e.stopPropagation();renameChat(c)}else openChat(c.id)});list.appendChild(el)})}
async function newChat(){const c=await api('/api/chats',{method:'POST',body:JSON.stringify({model:$('modelSelect').value})});currentChat=c.id;showWelcome();await loadChats();promptBox.focus()}
function showWelcome(){$('welcome').style.display='block';$('messages').classList.remove('visible');$('messages').innerHTML=''}
function addMessage(role,content='',streaming=false){$('welcome').style.display='none';const box=$('messages');box.classList.add('visible');const el=document.createElement('div');el.className='message '+role;el.innerHTML=`<div class="msg-avatar">${role==='assistant'?'✳':'Y'}</div><div class="message-body"><div class="message-head">${role==='assistant'?'Nova':'You'}</div><div class="message-content">${streaming?'<span class="typing">Thinking…</span>':renderMarkdown(content)}</div><div class="message-tools"></div></div>`;box.appendChild(el);box.scrollIntoView({block:'end'});return el}
async function openChat(id){currentChat=id;const data=await api('/api/chats/'+id);$('welcome').style.display='none';const box=$('messages');box.innerHTML='';box.classList.add('visible');data.messages.forEach(m=>{const el=addMessage(m.role,m.content);decorate(el)});$('modelSelect').value=data.chat.model;await loadChats();$('sidebar').classList.remove('open');box.scrollTop=box.scrollHeight}
async function renameChat(c){const title=prompt('Rename conversation:',c.title);if(title?.trim()){await api('/api/chats/'+c.id,{method:'PATCH',body:JSON.stringify({title:title.trim()})});loadChats()}}
function addTools(el,content){const tools=el.querySelector('.message-tools');tools.innerHTML='<button>Copy</button>';tools.firstChild.onclick=()=>{navigator.clipboard.writeText(content);toast('Copied to clipboard')}}
async function sendMessage(text){
 if(busy||!text.trim())return;
 if(!currentChat)await newChat();
 busy=true;$('sendBtn').disabled=true;addMessage('user',text);const answerEl=addMessage('assistant','',true);const contentEl=answerEl.querySelector('.message-content');let answer='';
 try{
  const response=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({chat_id:currentChat,message:text,model:$('modelSelect').value})});
  if(!response.ok){const err=await response.json();throw new Error(err.error||'Chat request failed')}
  const reader=response.body.getReader(),decoder=new TextDecoder();let buffer='';
  while(true){const {value,done}=await reader.read();if(done)break;buffer+=decoder.decode(value,{stream:true});const chunks=buffer.split('\n\n');buffer=chunks.pop();for(const chunk of chunks){const line=chunk.split('\n').find(x=>x.startsWith('data:'));if(!line)continue;const data=JSON.parse(line.slice(5).trim());if(data.error)throw new Error(data.error);if(data.token){answer+=data.token;contentEl.innerHTML=renderMarkdown(answer);decorate(answerEl);$('messages').scrollTop=$('messages').scrollHeight}}}
  if(!answer)contentEl.textContent='No response was returned.';addTools(answerEl,answer);await loadChats();
 }catch(e){contentEl.textContent=e.message;toast(e.message)}
 finally{busy=false;$('sendBtn').disabled=false;promptBox.focus()}
}
$('chatForm').addEventListener('submit',e=>{e.preventDefault();const text=promptBox.value.trim();if(!text)return;promptBox.value='';promptBox.style.height='auto';sendMessage(text)});
promptBox.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();$('chatForm').requestSubmit()}});
promptBox.addEventListener('input',()=>{promptBox.style.height='auto';promptBox.style.height=Math.min(promptBox.scrollHeight,180)+'px'});
$('newChat').onclick=newChat;$('clearBtn').onclick=()=>{promptBox.value='';promptBox.focus()};
$('themeBtn').onclick=()=>document.body.classList.toggle('dark');
$('menuBtn').onclick=()=>$('sidebar').classList.toggle('open');
document.querySelectorAll('.suggestion').forEach(b=>b.onclick=()=>{promptBox.value=b.dataset.prompt;promptBox.focus();promptBox.dispatchEvent(new Event('input'))});
(async()=>{try{await loadModels();await loadChats();showWelcome()}catch(e){toast('Could not initialize chat')}})();
