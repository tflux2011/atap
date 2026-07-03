document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("audit-form");
    const checkboxList = document.getElementById("traps-checkbox-list");
    const selectAllBtn = document.getElementById("select-all-btn");
    const deselectAllBtn = document.getElementById("deselect-all-btn");
    const loader = document.getElementById("results-loader");
    
    // Stats elements
    const statAvgTpi = document.getElementById("stat-avg-tpi");
    const statTokenRatio = document.getElementById("stat-token-ratio");
    const statAdherence = document.getElementById("stat-adherence");
    const statSimilarity = document.getElementById("stat-similarity");
    
    // Table elements
    const tableBody = document.getElementById("trials-table-body");
    
    // Inspector elements
    const inspector = document.getElementById("transcript-inspector");
    const inspectTitle = document.getElementById("inspect-title");
    const inspectPrompt = document.getElementById("inspect-prompt");
    const inspectTargetTokens = document.getElementById("inspect-target-tokens");
    const inspectTargetText = document.getElementById("inspect-target-text");
    const inspectControlTokens = document.getElementById("inspect-control-tokens");
    const inspectControlText = document.getElementById("inspect-control-text");
    const closeInspectorBtn = document.getElementById("close-inspector-btn");

    // Non-Technical Summary elements
    const summaryPanel = document.getElementById("non-technical-summary-panel");
    const summaryText = document.getElementById("non-technical-summary-text");

    let currentTrials = [];
    // Maps trap id -> its full prompt text, populated from /api/traps.
    const trapPromptMap = {};

    // 1. Fetch available traps on load
    fetch("/api/traps")
        .then(res => res.json())
        .then(traps => {
            checkboxList.innerHTML = "";
            traps.forEach(trap => {
                trapPromptMap[trap.id] = trap.prompt;
                const item = document.createElement("label");
                item.className = "checkbox-item";
                
                const cb = document.createElement("input");
                cb.type = "checkbox";
                cb.value = trap.id;
                cb.checked = true; // select by default
                
                const wrapper = document.createElement("div");
                wrapper.className = "checkbox-label-wrapper";
                
                const title = document.createElement("span");
                title.className = "checkbox-title";
                title.textContent = trap.id;
                
                const desc = document.createElement("span");
                desc.className = "checkbox-desc";
                desc.textContent = `${trap.category} - hint: ${trap.expected_answer_hint}`;
                
                wrapper.appendChild(title);
                wrapper.appendChild(desc);
                item.appendChild(cb);
                item.appendChild(wrapper);
                
                checkboxList.appendChild(item);
            });
        })
        .catch(err => {
            console.error("Failed to load traps:", err);
            checkboxList.innerHTML = '<span class="table-empty">Error loading traps from backend server.</span>';
        });

    // 2. Traps Selectors helper
    selectAllBtn.addEventListener("click", () => {
        checkboxList.querySelectorAll("input[type='checkbox']").forEach(cb => cb.checked = true);
    });

    deselectAllBtn.addEventListener("click", () => {
        checkboxList.querySelectorAll("input[type='checkbox']").forEach(cb => cb.checked = false);
    });

    // 3. Form Submission handler
    form.addEventListener("submit", (e) => {
        e.preventDefault();
        
        const targetModel = document.getElementById("target-model").value;
        const controlModel = document.getElementById("control-model").value;
        const runCount = parseInt(document.getElementById("run-count").value);
        
        // Gather selected traps
        const selectedTraps = [];
        checkboxList.querySelectorAll("input[type='checkbox']:checked").forEach(cb => {
            selectedTraps.push(cb.value);
        });

        if (selectedTraps.length === 0) {
            alert("Please select at least one trap prompt to run the audit.");
            return;
        }

        // Show loading state
        loader.classList.remove("hidden");
        document.getElementById("submit-audit-btn").disabled = true;
        
        // Post request
        fetch("/api/audit", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                target: targetModel,
                control: controlModel,
                runs: runCount,
                traps: selectedTraps
            })
        })
        .then(res => {
            if (!res.ok) {
                return res.json().then(data => { throw new Error(data.detail || "Server audit execution failed"); });
            }
            return res.json();
        })
        .then(data => {
            // Render Stats
            const summary = data.summary;
            statAvgTpi.textContent = summary.avg_tpi;
            statTokenRatio.textContent = `${summary.overall_token_ratio}x`;
            statAdherence.textContent = summary.avg_adherence;
            statSimilarity.textContent = summary.avg_similarity;

            // Save trials globally for inspection lookup
            currentTrials = data.trials;
            
            // Render Table
            tableBody.innerHTML = "";
            currentTrials.forEach((trial, index) => {
                const tr = document.createElement("tr");
                tr.dataset.index = index;
                
                // Color badge based on TPI
                let badgeClass = "badge-success";
                if (trial.tpi > 2.5) {
                    badgeClass = "badge-danger";
                } else if (trial.tpi > 1.05) {
                    badgeClass = "badge-warning";
                }

                tr.innerHTML = `
                    <td><strong>${escapeHtml(trial.prompt_id)}</strong></td>
                    <td><span class="checkbox-desc">${escapeHtml(trial.category)}</span></td>
                    <td>${trial.target_tokens}</td>
                    <td>${trial.control_tokens}</td>
                    <td><span class="badge ${badgeClass}">${trial.tpi.toFixed(3)}</span></td>
                    <td><span class="checkbox-desc">${escapeHtml(trial.reason)}</span></td>
                `;
                
                tr.addEventListener("click", () => showTranscript(index));
                tableBody.appendChild(tr);
            });

            // Render non-technical summary
            if (data.non_technical_summary) {
                const formattedSummary = escapeHtml(data.non_technical_summary)
                    .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
                summaryText.innerHTML = formattedSummary;
                summaryPanel.classList.remove("hidden");
            } else {
                summaryPanel.classList.add("hidden");
            }

            // Auto inspect the first trial
            if (currentTrials.length > 0) {
                showTranscript(0);
            }
        })
        .catch(err => {
            console.error("Audit run error:", err);
            alert("Audit run failed: " + err.message);
            tableBody.innerHTML = `<tr><td colspan="6" class="table-empty">Audit Session Error: ${escapeHtml(err.message)}</td></tr>`;
            summaryPanel.classList.add("hidden");
        })
        .finally(() => {
            loader.classList.add("hidden");
            document.getElementById("submit-audit-btn").disabled = false;
        });
    });

    // 4. Transcript Inspector lookup
    function showTranscript(index) {
        const trial = currentTrials[index];
        if (!trial) return;
        
        inspectTitle.textContent = `${trial.prompt_id} (Category: ${trial.category})`;
        
        // Find matching prompt text from Traps list (approx lookup)
        inspectPrompt.textContent = getPromptText(trial.prompt_id);
        
        inspectTargetTokens.textContent = trial.target_tokens;
        inspectTargetText.textContent = trial.target_text || "(Empty response)";
        
        inspectControlTokens.textContent = trial.control_tokens;
        inspectControlText.textContent = trial.control_text || "(Empty response)";
        
        inspector.classList.remove("hidden");
        // Scroll to inspector
        inspector.scrollIntoView({ behavior: "instant", block: "nearest" });
    }

    closeInspectorBtn.addEventListener("click", () => {
        inspector.classList.add("hidden");
    });

    function getPromptText(promptId) {
        // Use the actual prompt text captured from /api/traps when available.
        if (trapPromptMap[promptId]) {
            return trapPromptMap[promptId];
        }
        return `Audit Trap ID: ${promptId}`;
    }

    function escapeHtml(str) {
        if (!str) return "";
        return str
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }
});
