<h1>Solar Flare Dashboard</h1>
<p>Explore solar flare data collected from NASA.</p>

<div>
  <label>
    Flare class:
    <input type="text" bind:value={classType} placeholder="e.g. M3.5" />
  </label>

  <label>
    Start date:
    <input type="date" bind:value={startDate} />
  </label>

  <label>
    End date:
    <input type="date" bind:value={endDate} />
  </label>

  <button onclick={loadFlares}>Apply filters</button>

  <button onclick={clearFilters}>Clear filters</button>
</div>

{#if detailLoading}
  <p>Loading flare details...</p>
{:else if detailError}
  <p>Could not load flare details.</p>
{:else if selectedFlare}
  <h2>Flare details</h2>
  <p>ID: {selectedFlare.flare_id}</p>
  <p>Class: {selectedFlare.class_type ?? "Unknown"}</p>
  <p>Start: {formatTime(selectedFlare.start_time)} UTC</p>
  <p>Peak: {formatTime(selectedFlare.peak_time)} UTC</p>
  <p>Duration: {selectedFlare.duration_minutes ?? "Unknown"} minutes</p>
  <p>Active region: {selectedFlare.active_region ?? "Unknown"}</p>
{/if}

{#if loading}
  <p>Loading flares... This may take a minute.</p>
{:else if error}
  <p>Could not load flare data. Please try again later.</p>
{:else if flares.length === 0}
  <p>No flares found.</p>
{:else}
  <table>
    <thead>
      <tr>
        <th>Class</th>
        <th>Start time (UTC)</th>
        <th>Duration (minutes)</th>
        <th>Active region</th>
      </tr>
    </thead>

    <tbody>
      {#each flares as flare}
        <tr>
          <td>
            <button onclick={() => {loadFlare(flare.flare_id)}}>
            {flare.class_type ?? "Unknown"}
          </button>
          </td>
          <td>{formatTime(flare.start_time)}</td>
          <td>{flare.duration_minutes ?? "Unknown"}</td>
          <td>{flare.active_region ?? "Unknown"}</td>
        </tr>
      {/each}
    </tbody>
  </table>
{/if}

<script>
  import {onMount} from "svelte";
  const apiUrl = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

  let flares = $state([]);

  let loading = $state(true);
  let error = $state(false);

  //Filters
  let classType = $state("");
  let startDate = $state("");
  let endDate = $state("");

  //Loading one flare
  let selectedFlare = $state(null);
  let detailLoading = $state(false);
  let detailError = $state(false);

  onMount(() => loadFlares());

  function formatTime(timestamp) {
    if (timestamp == null) {
      return "Unknown";
    }

    return new Date(timestamp).toLocaleString("en-US", {timeZone: "UTC"});
  }

  function loadFlares() {
    loading = true;
    error = false;

    const params = new URLSearchParams();

    if (classType) {
      params.append("class_type", classType);
    }

    if (startDate) {
      params.append("start_date", startDate);
    }

    if (endDate) {
      params.append("end_date", endDate);
    }

    fetch(`${apiUrl}/flares?${params}`)
      .then((response) => {
        if (!response.ok) {
          throw new Error("Could not load flares");
        }
        return response.json();
      })
      .then((data) => {flares = data})
      .catch((err) => {
        console.error(err);
        error = true;
      })
      .finally(() => {
        loading = false;
      })
  }

  function loadFlare(flareId) {
    detailLoading = true;
    detailError = false;
    selectedFlare = null;

    fetch(`${apiUrl}/flares/${encodeURIComponent(flareId)}`)
      .then((response) => {
        if (!response.ok) {
          throw new Error("Could not load flare");
        }
        return response.json();
      })
      .then((data) => {selectedFlare = data})
      .catch((err) => {
        console.error(err);
        detailError = true;
      })
      .finally(() => {
        detailLoading = false;
      })
  }

  function clearFilters() {
    classType = "";
    startDate = "";
    endDate = "";
    loadFlares();
  }

</script>

<style>
  table {
    width: fit-content;
    margin: 0 auto;
    text-align: left;
  }
</style>