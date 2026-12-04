<script>
  import { onMount } from "svelte";

  const apiUrl = (
    import.meta.env.VITE_API_URL ||
    (import.meta.env.DEV ? "http://127.0.0.1:5000" : "")
  ).replace(/\/$/, "");
  const resources = {
    categorias: {
      label: "Categorías",
      singular: "categoría",
      path: "/categorias",
      columns: [
        { label: "Nombre", key: "nombre" },
        { label: "Descripción", key: "descripcion" },
      ],
      fields: [
        { key: "nombre", label: "Nombre", type: "text", required: true },
        { key: "descripcion", label: "Descripción", type: "textarea" },
      ],
    },
    productos: {
      label: "Productos",
      singular: "producto",
      path: "/products",
      columns: [
        { label: "Nombre", key: "nombre" },
        { label: "Precio", key: "precio", format: "currency" },
        { label: "Stock mínimo", key: "stock_min" },
        { label: "Categoría", key: "categoria_nombre" },
        { label: "Disponible", key: "disponible", format: "boolean" },
      ],
      fields: [
        { key: "nombre", label: "Nombre", type: "text", required: true },
        { key: "descripcion", label: "Descripción", type: "textarea" },
        { key: "precio", label: "Precio", type: "number", min: "0.01", step: "0.01", required: true },
        { key: "stock_min", label: "Stock mínimo", type: "number", min: "0", step: "1", required: true },
        { key: "categoria_id", label: "Categoría", type: "select", options: "categorias", required: true },
        { key: "disponible", label: "Disponible", type: "checkbox", defaultValue: true },
      ],
    },
    entradas: {
      label: "Entradas",
      singular: "entrada",
      path: "/entradas",
      columns: [
        { label: "Producto", key: "producto_nombre" },
        { label: "Cantidad", key: "cantidad" },
        { label: "Factura", key: "factura" },
        { label: "Stand", key: "stand" },
        { label: "Ubicación", key: "ubicacion" },
        { label: "Fecha", key: "fecha" },
      ],
      fields: [
        { key: "entra_producto_id", readKey: "producto_id", label: "Producto", type: "select", options: "productos", required: true },
        { key: "entra_cantidad", readKey: "cantidad", label: "Cantidad", type: "number", min: "1", step: "1", required: true },
        { key: "entra_factura", readKey: "factura", label: "Factura", type: "text", required: true },
        { key: "entra_stand", readKey: "stand", label: "Stand", type: "text", required: true },
        { key: "entra_ubicacion", readKey: "ubicacion", label: "Ubicación", type: "text", required: true },
      ],
    },
  };

  let activeKey = "productos";
  let records = [];
  let catalogs = { categorias: [], productos: [] };
  let form = {};
  let editingId = null;
  let busy = false;
  let loading = true;
  let message = "";
  let messageType = "success";

  $: resource = resources[activeKey];

  function emptyForm() {
    return Object.fromEntries(
      resource.fields.map((field) => [
        field.key,
        field.defaultValue ?? (field.type === "checkbox" ? false : ""),
      ]),
    );
  }

  function showMessage(text, type = "success") {
    message = text;
    messageType = type;
  }

  async function apiRequest(path, options = {}) {
    if (!apiUrl) {
      throw new Error("La interfaz está publicada, pero falta configurar VITE_API_URL con la URL pública del backend Flask para usar el CRUD.");
    }

    let response;
    try {
      response = await fetch(`${apiUrl}${path}`, options);
    } catch (error) {
      throw new Error(`No se pudo conectar con la API (${apiUrl}). Verifica que el backend esté ejecutándose y que VITE_API_URL sea correcto.`);
    }

    const text = await response.text();
    let data = null;
    if (text) {
      try {
        data = JSON.parse(text);
      } catch {
        data = null;
      }
    }
    if (!response.ok) {
      const fallback = text.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ").trim();
      throw new Error(data?.mensaje || data?.error || fallback || `Error HTTP ${response.status}`);
    }
    if (text && data === null) {
      throw new Error("La API devolvió una respuesta que no es JSON válido.");
    }
    return data;
  }

  async function loadData() {
    loading = true;
    if (!apiUrl) {
      showMessage("La interfaz está publicada, pero falta configurar VITE_API_URL con la URL pública del backend Flask para usar el CRUD.", "error");
      loading = false;
      return;
    }
    try {
      const [categorias, productos, entradas] = await Promise.all([
        apiRequest("/categorias"),
        apiRequest("/products"),
        apiRequest("/entradas"),
      ]);
      catalogs = { categorias, productos };
      records = { categorias, productos, entradas }[activeKey];
      message = "";
    } catch (error) {
      showMessage(error.message, "error");
    } finally {
      loading = false;
    }
  }

  function changeSection(key) {
    activeKey = key;
    form = emptyForm();
    editingId = null;
    records = { categorias: catalogs.categorias, productos: catalogs.productos, entradas: [] }[key];
    loadData();
  }

  function startEdit(record) {
    editingId = record.id;
    form = Object.fromEntries(
      resource.fields.map((field) => [
        field.key,
        record[field.readKey || field.key] ?? (field.type === "checkbox" ? false : ""),
      ]),
    );
    showMessage(`Editando ${resource.singular} #${record.id}`);
  }

  function cancelEdit() {
    editingId = null;
    form = emptyForm();
    message = "";
  }

  function payloadFromForm() {
    return Object.fromEntries(
      resource.fields.map((field) => {
        let value = form[field.key];
        if (field.type === "number" || field.type === "select") {
          value = Number(value);
        }
        return [field.key, value];
      }),
    );
  }

  async function saveRecord(event) {
    event.preventDefault();
    busy = true;
    try {
      const path = editingId === null ? resource.path : `${resource.path}/${editingId}`;
      await apiRequest(path, {
        method: editingId === null ? "POST" : "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payloadFromForm()),
      });
      showMessage(`${resource.singular[0].toUpperCase()}${resource.singular.slice(1)} ${editingId === null ? "creada" : "actualizada"} correctamente.`);
      editingId = null;
      form = emptyForm();
      await loadData();
    } catch (error) {
      showMessage(error.message, "error");
    } finally {
      busy = false;
    }
  }

  async function deleteRecord(record) {
    if (!window.confirm(`¿Eliminar ${resource.singular} "${record.nombre || record.producto_nombre}"?`)) return;
    busy = true;
    try {
      await apiRequest(`${resource.path}/${record.id}`, { method: "DELETE" });
      if (editingId === record.id) cancelEdit();
      showMessage(`${resource.singular[0].toUpperCase()}${resource.singular.slice(1)} eliminada correctamente.`);
      await loadData();
    } catch (error) {
      showMessage(error.message, "error");
    } finally {
      busy = false;
    }
  }

  function displayValue(record, column) {
    const value = record[column.key];
    if (value === null || value === undefined || value === "") return "—";
    if (column.format === "currency") {
      return new Intl.NumberFormat("es-CO", { style: "currency", currency: "COP" }).format(value);
    }
    if (column.format === "boolean") return value ? "Sí" : "No";
    return value;
  }

  onMount(() => {
    form = emptyForm();
    loadData();
  });
</script>

<svelte:head>
  <title>Inventario | CRUD</title>
  <meta name="description" content="Administración de categorías, productos y entradas de inventario." />
</svelte:head>

<div class="page-shell">
  <header class="topbar">
    <a class="brand" href="/" aria-label="Inicio de inventario">
      <span class="brand-mark">I</span>
      <span>Inventario<span class="brand-subtitle">Panel de administración</span></span>
    </a>
    <span class="api-status"><span class="status-dot"></span> {apiUrl ? "API REST conectada por configuración" : "Backend no configurado"}</span>
  </header>

  <main>
    <section class="intro">
      <div>
        <p class="eyebrow">GESTIÓN DE DATOS</p>
        <h1>Control de inventario</h1>
        <p class="intro-copy">Administra tus categorías, productos y entradas desde un solo lugar.</p>
      </div>
      <div class="intro-icon" aria-hidden="true">▦</div>
    </section>

    <nav class="tabs" aria-label="Secciones de inventario">
      {#each Object.entries(resources) as [key, item]}
        <button class:active={activeKey === key} type="button" onclick={() => changeSection(key)}>
          {item.label}
          <span class="tab-count">{key === "entradas" ? "↗" : catalogs[key]?.length ?? 0}</span>
        </button>
      {/each}
    </nav>

    {#if message}
      <div class:alert-error={messageType === "error"} class="alert" role="status">
        <span>{messageType === "error" ? "!" : "✓"}</span>
        <p>{message}</p>
        <button type="button" class="alert-close" aria-label="Cerrar aviso" onclick={() => (message = "")}>×</button>
      </div>
    {/if}

    <div class="content-grid">
      <section class="panel list-panel">
        <div class="panel-heading">
          <div>
            <p class="eyebrow">REGISTROS</p>
            <h2>{resource.label}</h2>
          </div>
          <button type="button" class="button button-quiet" onclick={loadData} disabled={loading}>
            <span aria-hidden="true">↻</span> Actualizar
          </button>
        </div>

        {#if loading}
          <div class="empty-state"><span class="loader"></span><p>Cargando registros...</p></div>
        {:else if records.length === 0}
          <div class="empty-state">
            <span class="empty-icon">▤</span>
            <h3>Aún no hay {resource.label.toLowerCase()}</h3>
            <p>Usa el formulario para crear el primer registro.</p>
          </div>
        {:else}
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  {#each resource.columns as column}
                    <th>{column.label}</th>
                  {/each}
                  <th class="actions-heading">Acciones</th>
                </tr>
              </thead>
              <tbody>
                {#each records as record (record.id)}
                  <tr>
                    <td class="id-cell">#{record.id}</td>
                    {#each resource.columns as column}
                      <td>{displayValue(record, column)}</td>
                    {/each}
                    <td class="row-actions">
                      <button type="button" class="icon-button edit-button" aria-label={`Editar ${resource.singular}`} title="Editar" onclick={() => startEdit(record)}>✎</button>
                      <button type="button" class="icon-button delete-button" aria-label={`Eliminar ${resource.singular}`} title="Eliminar" disabled={busy} onclick={() => deleteRecord(record)}>⌫</button>
                    </td>
                  </tr>
                {/each}
              </tbody>
            </table>
          </div>
        {/if}
      </section>

      <aside class="panel form-panel">
        <div class="panel-heading form-heading">
          <div>
            <p class="eyebrow">{editingId === null ? "NUEVO REGISTRO" : `EDITANDO #${editingId}`}</p>
            <h2>{editingId === null ? `Crear ${resource.singular}` : `Editar ${resource.singular}`}</h2>
          </div>
          <span class="form-icon">＋</span>
        </div>

        <form onsubmit={saveRecord}>
          {#each resource.fields as field}
            <div class:checkbox-field={field.type === "checkbox"} class="field">
              {#if field.type === "checkbox"}
                <label class="checkbox-label">
                  <input type="checkbox" bind:checked={form[field.key]} />
                  <span>{field.label}</span>
                </label>
              {:else}
                <label for={field.key}>{field.label}{field.required ? " *" : ""}</label>
                {#if field.type === "textarea"}
                  <textarea id={field.key} bind:value={form[field.key]} rows="3" placeholder={`Escribe ${field.label.toLowerCase()}`}></textarea>
                {:else if field.type === "select"}
                  <select id={field.key} bind:value={form[field.key]} required={field.required}>
                    <option value="">Selecciona {field.label.toLowerCase()}</option>
                    {#each catalogs[field.options] as option}
                      <option value={option.id}>{option.nombre}</option>
                    {/each}
                  </select>
                {:else}
                  <input
                    id={field.key}
                    type={field.type}
                    bind:value={form[field.key]}
                    min={field.min}
                    step={field.step}
                    required={field.required}
                    placeholder={field.type === "number" ? "0" : `Escribe ${field.label.toLowerCase()}`}
                  />
                {/if}
              {/if}
            </div>
          {/each}
          <div class="form-actions">
            {#if editingId !== null}
              <button type="button" class="button button-quiet" onclick={cancelEdit} disabled={busy}>Cancelar</button>
            {/if}
            <button type="submit" class="button button-primary" disabled={busy}>
              {busy ? "Guardando..." : editingId === null ? "Crear registro" : "Guardar cambios"}
            </button>
          </div>
        </form>
        <p class="form-footnote"><span>*</span> Campos obligatorios</p>
      </aside>
    </div>
  </main>

  <footer>Gestión de inventario <span>·</span> API Flask + SQLAlchemy <span>·</span> Interfaz Svelte</footer>
</div>
