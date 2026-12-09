/* Navegação de consulta inspirada nos fluxos observados, com identidade Holocron. */
const style = document.createElement('style');
style.textContent = `
  .layout { display: block }
  #list { overflow-x: auto }
  #list table { width: 100%; min-width: 710px; border-collapse: collapse }
  #list th { padding: 14px; text-align: center; background: #e5e5df; text-transform: uppercase; font-size: 12px; border-right: 1px solid #d4d6cf }
  #list td { padding: 15px; vertical-align: top; border-top: 1px solid #e5e7e0; border-right: 1px solid #edeae4 }
  #list tr:hover td { background: #f4f5ef }
  #list .record { padding: 0; background: transparent; color: #354c39; font-weight: 600; text-align: left }
  #list .record:hover { text-decoration: underline }
  #detail { min-height: 0; margin-top: 20px }
  #status-filter { padding: 11px; background: white; border: 0; border-radius: 7px }
  #more { margin: 15px }
`;
document.head.append(style);
const logoutButton = document.createElement('button');
logoutButton.textContent = 'Sair';
logoutButton.setAttribute('aria-label', 'Encerrar sessão');
logoutButton.hidden = true;
logoutButton.onclick = async () => {
  await post('/api/logout', {});
  location.reload();
};
document.querySelector('header').append(logoutButton);
fetch('/api/status').then(response => response.json()).then(status => {
  logoutButton.hidden = !status.usuario;
  $('invites').hidden = true;
});
labels.financeiro = 'Financeiro';
const financeButton = document.createElement('button');
financeButton.dataset.tab = 'financeiro';
financeButton.textContent = 'Financeiro';
document.querySelector('header nav').append(financeButton);
financeButton.onclick = () => {
  state.tab = 'financeiro';
  document.querySelectorAll('[data-tab]').forEach(item => item.classList.toggle('active', item === financeButton));
  $('search').value = '';
  load();
};
const financeFilter = document.createElement('select');
financeFilter.setAttribute('aria-label', 'Tipo de registro financeiro');
for (const [value, title] of [['entradas', 'Entradas'], ['honorarios', 'Honorários'], ['despesas', 'Despesas']]) {
  const option = document.createElement('option');
  option.value = value;
  option.textContent = title;
  financeFilter.append(option);
}
financeFilter.onchange = () => load();
document.querySelector('#workspace .toolbar:has(#search)').append(financeFilter);

const statusFilter = document.createElement('select');
statusFilter.id = 'status-filter';
statusFilter.setAttribute('aria-label', 'Status dos processos');
for (const [value, title] of [['ativos', 'Ativos'], ['encerrados', 'Encerrados'], ['todos', 'Todos']]) {
  const option = document.createElement('option');
  option.value = value;
  option.textContent = title;
  statusFilter.append(option);
}
document.querySelector('#workspace .toolbar:has(#search)').append(statusFilter);
const more = document.createElement('button');
more.id = 'more';
more.textContent = 'Carregar mais';
more.hidden = true;
document.querySelector('.layout').after(more);
statusFilter.onchange = () => load();
more.onclick = () => load(true);

render = function () {
  $('heading').textContent = state.tab === 'processos' ? 'Processos e casos' : labels[state.tab];
  $('count').textContent = `${state.items.length} de ${state.total} registros`;
  more.hidden = state.items.length >= state.total;
  statusFilter.hidden = state.tab !== 'processos';
  financeFilter.hidden = state.tab !== 'financeiro';
  $('list').replaceChildren();
  const columns = state.tab === 'processos'
    ? ['TÍTULO', 'CLIENTE / PASTA', 'AÇÃO / FORO', 'ÚLT. MOV.']
    : state.tab === 'contatos' ? ['NOME', 'TIPO', 'TELEFONE', 'E-MAIL']
      : state.tab === 'financeiro' ? ['DESCRIÇÃO', 'VENCIMENTO', 'VALOR', 'STATUS']
        : ['USUÁRIO', 'PERFIL', 'STATUS'];
  const table = document.createElement('table');
  const header = document.createElement('tr');
  for (const title of columns) {
    const th = document.createElement('th');
    th.textContent = title;
    header.append(th);
  }
  table.append(header);
  for (const row of state.items) {
    const tr = document.createElement('tr');
    const name = document.createElement('td');
    const open = document.createElement('button');
    open.className = 'record';
    open.textContent = state.tab === 'financeiro' ? row.Descrição || row.Descrições || row.Tipo || row['Código'] : label(row);
    open.onclick = async () => {
      state.selected = row;
      const detail = $('detail');
      detail.replaceChildren();
      const heading = document.createElement('h2');
      heading.textContent = open.textContent;
      const fields = document.createElement('div');
      fields.className = 'fields';
      for (const [key, value] of Object.entries(row)) {
        if (!value) continue;
        const field = document.createElement('div');
        field.className = 'field';
        const caption = document.createElement('small');
        caption.textContent = key;
        const content = document.createElement('div');
        content.textContent = value;
        field.append(caption, content);
        fields.append(field);
      }
      detail.append(heading, fields);
      detail.scrollIntoView({behavior: 'smooth', block: 'start'});
      if (state.tab === 'processos') {
        const related = document.createElement('div');
        related.textContent = 'Carregando informações vinculadas…';
        detail.append(related);
        try {
          const response = await fetch(`/api/processo/${encodeURIComponent(row['Código'])}`);
          const data = await response.json();
          if (!response.ok) throw Error(data.erro || 'Falha na leitura');
          related.replaceChildren();
          const groups = [
            ['tarefas', 'Tarefas', 'Descrição', 'Data de vencimento'],
            ['eventos', 'Eventos', 'Descrição', 'Data de início'],
            ['audiencias', 'Audiências', 'Nome', 'Data de início'],
            ['historicos', 'Histórico', 'Descrição', 'Data'],
            ['documentos', 'Documentos', 'Descrição', 'Data de criação'],
            ['honorarios', 'Honorários', 'Descrição', 'Valor'],
            ['despesas', 'Despesas', 'Descrição', 'Valor'],
          ];
          for (const [key, title, description, date] of groups) {
            const section = document.createElement('section');
            section.className = 'related-section';
            const heading = document.createElement('h3');
            heading.textContent = `${title} (${data[key].length})`;
            section.append(heading);
            for (const item of data[key].slice(0, 30)) {
              const entry = document.createElement('div');
              entry.className = 'related-entry';
              const main = document.createElement('span');
              main.textContent = item[description] || 'Registro';
              const meta = document.createElement('small');
              meta.textContent = item[date] || '';
              entry.append(main, meta);
              section.append(entry);
            }
            if (data[key].length > 30) {
              const note = document.createElement('p');
              note.textContent = `Exibindo os primeiros 30 de ${data[key].length} registros.`;
              section.append(note);
            }
            related.append(section);
          }
        } catch (error) {
          related.textContent = `Não foi possível carregar os vínculos: ${error.message}`;
        }
      }
      if (state.tab === 'contatos') {
        const related = document.createElement('section');
        related.className = 'related-section';
        related.textContent = 'Carregando processos do contato…';
        detail.append(related);
        try {
          const response = await fetch(`/api/contato/${encodeURIComponent(row['Código'])}`);
          const data = await response.json();
          if (!response.ok) throw Error(data.erro || 'Falha na leitura');
          related.replaceChildren();
          const heading = document.createElement('h3');
          heading.textContent = `Processos e casos (${data.processos.length})`;
          related.append(heading);
          for (const process of data.processos) {
            const entry = document.createElement('div');
            entry.className = 'related-entry';
            const title = document.createElement('span');
            title.textContent = process.Titulo || 'Processo';
            const number = document.createElement('small');
            number.textContent = process['Número do processo'] || process.Pasta || '';
            entry.append(title, number);
            related.append(entry);
          }
        } catch (error) {
          related.textContent = `Não foi possível carregar processos: ${error.message}`;
        }
      }
    };
    name.append(open);
    if (state.tab === 'processos') {
      const number = document.createElement('span');
      number.className = 'muted';
      number.textContent = [row.Tipo, row.Status, row['Número do processo']].filter(Boolean).join(' · ');
      name.append(document.createElement('br'), number);
      addCells(tr, [name, [row.Cliente, row.Pasta].filter(Boolean).join(' · '), row['Tipo de ação'] || row['Nome da Vara'], row['Última movimentação']]);
    } else if (state.tab === 'contatos') {
      addCells(tr, [name, row['Tipo do contato'], row['Número dos telefones'], row['Endereços de email']]);
    } else if (state.tab === 'financeiro') {
      addCells(tr, [name, row['Data de vencimento'] || row.Data, row.Valor || row.Valores, row.Status]);
    } else {
      addCells(tr, [name, row.Perfil, row.Status]);
    }
    table.append(tr);
  }
  $('list').append(table);
  if (!state.items.length) $('list').textContent = 'Nenhum registro encontrado.';
};

const relatedStyle = document.createElement('style');
relatedStyle.textContent = '.related-section{margin-top:24px;padding-top:12px;border-top:1px solid #dedfd8}.related-section h3{font-size:16px}.related-entry{padding:9px 0;border-bottom:1px solid #eef0ea;display:flex;gap:16px;justify-content:space-between}.related-entry small{color:#6c746b;white-space:nowrap}';
document.head.append(relatedStyle);

function addCells(tr, values) {
  for (const value of values) {
    const td = value instanceof HTMLElement ? value : document.createElement('td');
    if (!(value instanceof HTMLElement)) td.textContent = value || '';
    tr.append(td);
  }
}

load = async function (append = false) {
  try {
    const params = new URLSearchParams({q: $('search').value, status: statusFilter.value, offset: append ? state.items.length : 0});
    const endpoint = state.tab === 'financeiro' ? financeFilter.value : state.tab;
    const response = await fetch(`/api/${endpoint}?${params}`);
    const data = await response.json();
    if (!response.ok) throw Error(data.erro);
    state.items = append ? state.items.concat(data.items) : data.items;
    state.total = data.total;
    if (!append) $('detail').replaceChildren();
    render();
  } catch (error) {
    $('list').textContent = `Erro ao ler backup: ${error.message}`;
  }
};
