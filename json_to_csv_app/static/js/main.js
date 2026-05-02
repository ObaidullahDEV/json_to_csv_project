document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileUpload = document.getElementById('file-upload');
    const fileNameDisplay = document.getElementById('selected-file-name');
    const rawJsonInput = document.getElementById('raw-json');
    const uploadBtn = document.getElementById('upload-btn');
    const resetBtn = document.getElementById('reset-btn');
    const downloadBtn = document.getElementById('download-btn');
    const msgContainer = document.getElementById('message-container');
    
    let selectedFile = null;
    let currentPage = 1;
    const perPage = 50;

    const prevBtn = document.getElementById('prev-page');
    const nextBtn = document.getElementById('next-page');
    const pageInfo = document.getElementById('page-info');

    if (prevBtn) {
        prevBtn.addEventListener('click', () => {
            if (currentPage > 1) {
                currentPage--;
                updateStats();
            }
        });
    }

    if (nextBtn) {
        nextBtn.addEventListener('click', () => {
            currentPage++;
            updateStats();
        });
    }

    // Load initial stats
    updateStats();

    // Drag and drop handlers
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        
        if (e.dataTransfer.files.length) {
            handleFileSelect(e.dataTransfer.files[0]);
        }
    });

    // File input handler
    fileUpload.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleFileSelect(e.target.files[0]);
        }
    });

    function handleFileSelect(file) {
        if (!file.name.endsWith('.json')) {
            showMessage('Please select a JSON file.', 'error');
            return;
        }
        selectedFile = file;
        fileNameDisplay.textContent = `Selected: ${file.name}`;
        rawJsonInput.value = ''; // clear text if file selected
    }

    rawJsonInput.addEventListener('input', () => {
        if (rawJsonInput.value.trim() !== '') {
            selectedFile = null;
            fileUpload.value = '';
            fileNameDisplay.textContent = '';
        }
    });

    function showMessage(text, type) {
        msgContainer.textContent = text;
        msgContainer.className = `message ${type}`;
        setTimeout(() => {
            msgContainer.className = 'message hidden';
        }, 5000);
    }

    uploadBtn.addEventListener('click', async () => {
        const formData = new FormData();
        const rawJsonText = rawJsonInput.value.trim();

        if (selectedFile) {
            formData.append('file', selectedFile);
        } else if (rawJsonText) {
            try {
                // simple validation
                JSON.parse(rawJsonText);
                formData.append('raw_json', rawJsonText);
            } catch (e) {
                showMessage('Invalid JSON text format.', 'error');
                return;
            }
        } else {
            showMessage('Please select a file or paste JSON text.', 'error');
            return;
        }

        uploadBtn.disabled = true;
        uploadBtn.textContent = 'Uploading...';
        showMessage('Processing...', 'info');

        try {
            const response = await fetch('/upload', {
                method: 'POST',
                body: formData
            });

            const result = await response.json();

            if (response.ok) {
                let msg = result.message + ` Added: ${result.added} rows.`;
                if (result.duplicates > 0) {
                    msg += ` Ignored ${result.duplicates} duplicates.`;
                }
                showMessage(msg, 'success');
                // clear inputs
                selectedFile = null;
                fileUpload.value = '';
                fileNameDisplay.textContent = '';
                rawJsonInput.value = '';
                updateStats();
            } else {
                showMessage(result.error || 'Upload failed.', 'error');
            }
        } catch (error) {
            showMessage(`Error: ${error.message}`, 'error');
        } finally {
            uploadBtn.disabled = false;
            uploadBtn.textContent = 'Upload & Append';
        }
    });

    resetBtn.addEventListener('click', async () => {
        if (!confirm('Are you sure you want to delete the CSV and all stored data? This cannot be undone.')) {
            return;
        }

        try {
            const response = await fetch('/reset', { method: 'POST' });
            if (response.ok) {
                showMessage('CSV file has been successfully reset.', 'success');
                updateStats();
            } else {
                showMessage('Failed to reset CSV.', 'error');
            }
        } catch (e) {
            showMessage('Error resetting CSV.', 'error');
        }
    });

    downloadBtn.addEventListener('click', () => {
        window.location.href = '/download';
    });

    async function updateStats() {
        try {
            const response = await fetch(`/stats?page=${currentPage}&per_page=${perPage}`);
            const data = await response.json();
            
            document.getElementById('total-rows').textContent = data.rows;
            document.getElementById('total-cols').textContent = data.cols;

            if (pageInfo) {
                const totalPages = data.total_pages || 1;
                pageInfo.textContent = `Page ${data.page} of ${totalPages}`;
                if(prevBtn) prevBtn.disabled = data.page <= 1;
                if(nextBtn) nextBtn.disabled = data.page >= totalPages;
            }

            renderPreview(data.headers, data.preview);
        } catch (e) {
            console.error('Failed to fetch stats', e);
        }
    }

    function renderPreview(headers, rows) {
        const headerRow = document.getElementById('preview-headers');
        const body = document.getElementById('preview-body');

        headerRow.innerHTML = '';
        body.innerHTML = '';

        if (!headers || headers.length === 0) {
            body.innerHTML = '<tr><td colspan="100%" class="text-center">No data available. Upload some JSON to start!</td></tr>';
            return;
        }

        // Render Serial Number Header
        const snTh = document.createElement('th');
        snTh.textContent = 'S.No.';
        snTh.className = 'text-center';
        headerRow.appendChild(snTh);

        const actionTh = document.createElement('th');
        actionTh.textContent = 'Actions';
        headerRow.appendChild(actionTh);

        headers.forEach(header => {
            const th = document.createElement('th');
            th.textContent = header;
            headerRow.appendChild(th);
        });

        rows.forEach(rowObj => {
            const tr = document.createElement('tr');
            
            // Render SL Number
            const snTd = document.createElement('td');
            snTd.className = 'text-center';
            snTd.style.fontWeight = '600';
            snTd.textContent = rowObj.index + 1; // 1-based index
            tr.appendChild(snTd);

            // Render Delete Button Cell
            const actionTd = document.createElement('td');
            const deleteBtn = document.createElement('button');
            deleteBtn.textContent = 'Delete';
            deleteBtn.className = 'btn danger';
            deleteBtn.style.padding = '4px 8px';
            deleteBtn.style.fontSize = '0.8rem';
            deleteBtn.onclick = async () => {
                if (confirm('Are you sure you want to delete this row?')) {
                    try {
                        const response = await fetch('/delete/' + rowObj.index, { method: 'DELETE' });
                        const result = await response.json();
                        if (response.ok) {
                            showMessage(result.message, 'success');
                            updateStats(); // Refresh table
                        } else {
                            showMessage(result.error || 'Failed to delete row', 'error');
                        }
                    } catch (e) {
                        showMessage('Error deleting row.', 'error');
                    }
                }
            };
            actionTd.appendChild(deleteBtn);
            tr.appendChild(actionTd);

            // Render Row Data Cells
            rowObj.data.forEach(cell => {
                const td = document.createElement('td');
                td.textContent = cell;
                tr.appendChild(td);
            });
            body.appendChild(tr);
        });
    }
});
