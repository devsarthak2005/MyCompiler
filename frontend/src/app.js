// MyLang Compiler Frontend JavaScript

class MyLangCompiler {
    constructor() {
        this.apiBaseUrl = 'http://localhost:5000';
        this.codeEditor = document.getElementById('codeEditor');
        this.lineNumbers = document.getElementById('lineNumbers');
        this.status = document.getElementById('status');
        
        this.initializeEventListeners();
        this.updateLineNumbers();
        this.loadExamples();
    }

    initializeEventListeners() {
        // Editor events
        this.codeEditor.addEventListener('input', () => this.updateLineNumbers());
        this.codeEditor.addEventListener('scroll', () => this.syncLineNumbers());
        
        // Button events
        document.getElementById('executeBtn').addEventListener('click', () => this.executeCode());
        document.getElementById('compileBtn').addEventListener('click', () => this.compile());
        document.getElementById('validateBtn').addEventListener('click', () => this.validateSyntax());
        document.getElementById('clearBtn').addEventListener('click', () => this.clearEditor());
        document.getElementById('copyBtn').addEventListener('click', () => this.copyOutput());
        document.getElementById('copyExecutionBtn').addEventListener('click', () => this.copyExecutionOutput());
        
        // Tab events
        document.querySelectorAll('.tab-button').forEach(button => {
            button.addEventListener('click', (e) => this.switchTab(e.target.dataset.tab));
        });
        
        // Example selection
        document.getElementById('exampleSelect').addEventListener('change', (e) => {
            if (e.target.value) {
                this.loadExample(e.target.value);
            }
        });
    }

    updateLineNumbers() {
        const lines = this.codeEditor.value.split('\n');
        const lineNumbersText = lines.map((_, index) => index + 1).join('\n');
        this.lineNumbers.textContent = lineNumbersText;
    }

    syncLineNumbers() {
        this.lineNumbers.scrollTop = this.codeEditor.scrollTop;
    }

    setStatus(message, type = 'normal') {
        this.status.textContent = message;
        this.status.className = `status ${type}`;
    }

    async loadExamples() {
        try {
            const response = await fetch(`${this.apiBaseUrl}/examples`);
            const data = await response.json();
            
            const select = document.getElementById('exampleSelect');
            data.examples.forEach(example => {
                const option = document.createElement('option');
                option.value = example.name;
                option.textContent = `${example.name} - ${example.description}`;
                option.dataset.code = example.code;
                select.appendChild(option);
            });
        } catch (error) {
            console.error('Failed to load examples:', error);
        }
    }

    loadExample(exampleName) {
        const select = document.getElementById('exampleSelect');
        const option = Array.from(select.options).find(opt => opt.value === exampleName);
        if (option) {
            this.codeEditor.value = option.dataset.code;
            this.updateLineNumbers();
        }
    }

    clearEditor() {
        this.codeEditor.value = '';
        this.updateLineNumbers();
        this.clearOutputs();
        this.setStatus('Editor cleared');
    }

    clearOutputs() {
        document.getElementById('executionOutput').innerHTML = '<p class="placeholder">Execute your MyLang program to see results...</p>';
        document.getElementById('pythonOutput').innerHTML = '<code class="language-python"># Generated Python code will appear here...</code>';
        document.getElementById('tokensOutput').innerHTML = '<p class="placeholder">Tokens will appear here after compilation...</p>';
        document.getElementById('astOutput').innerHTML = '<code># AST will appear here after compilation...</code>';
        document.getElementById('errorsOutput').innerHTML = '<p class="placeholder">Compilation messages will appear here...</p>';
    }

    switchTab(tabName) {
        // Update tab buttons
        document.querySelectorAll('.tab-button').forEach(btn => btn.classList.remove('active'));
        document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
        
        // Update tab content
        document.querySelectorAll('.tab-pane').forEach(pane => pane.classList.remove('active'));
        document.getElementById(`${tabName}-tab`).classList.add('active');
    }

    async executeCode() {
        const sourceCode = this.codeEditor.value.trim();
        
        if (!sourceCode) {
            this.setStatus('Please enter some code to execute', 'error');
            return;
        }

        this.setStatus('Executing...', 'loading');
        
        // Add loading spinner to execute button
        const executeBtn = document.getElementById('executeBtn');
        const originalHTML = executeBtn.innerHTML;
        executeBtn.innerHTML = '<span class="loading-spinner"></span> Executing...';
        executeBtn.disabled = true;

        try {
            const response = await fetch(`${this.apiBaseUrl}/execute`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    source_code: sourceCode
                })
            });

            const data = await response.json();
            
            if (data.success) {
                this.displayExecutionResults(data);
                this.setStatus('Execution completed successfully!', 'success');
            } else {
                this.displayExecutionErrors(data);
                this.setStatus('Execution failed', 'error');
            }
            
        } catch (error) {
            console.error('Execution error:', error);
            this.setStatus('Failed to connect to compiler API', 'error');
            this.displayNetworkError(error);
        } finally {
            // Restore execute button
            executeBtn.innerHTML = originalHTML;
            executeBtn.disabled = false;
        }
    }

    async compile() {
        const sourceCode = this.codeEditor.value.trim();
        
        if (!sourceCode) {
            this.setStatus('Please enter some code to compile', 'error');
            return;
        }

        this.setStatus('Compiling...', 'loading');
        
        // Add loading spinner to compile button
        const compileBtn = document.getElementById('compileBtn');
        const originalHTML = compileBtn.innerHTML;
        compileBtn.innerHTML = '<span class="loading-spinner"></span> Compiling...';
        compileBtn.disabled = true;

        try {
            const response = await fetch(`${this.apiBaseUrl}/compile`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    source_code: sourceCode
                })
            });

            const data = await response.json();
            
            if (data.success) {
                this.displayResults(data);
                this.setStatus('Compilation successful!', 'success');
            } else {
                this.displayErrors(data);
                this.setStatus('Compilation failed', 'error');
            }
            
        } catch (error) {
            console.error('Compilation error:', error);
            this.setStatus('Failed to connect to compiler API', 'error');
            this.displayNetworkError(error);
        } finally {
            // Restore compile button
            compileBtn.innerHTML = originalHTML;
            compileBtn.disabled = false;
        }
    }

    async validateSyntax() {
        const sourceCode = this.codeEditor.value.trim();
        
        if (!sourceCode) {
            this.setStatus('Please enter some code to validate', 'error');
            return;
        }

        this.setStatus('Validating syntax...', 'loading');

        try {
            const response = await fetch(`${this.apiBaseUrl}/validate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    source_code: sourceCode
                })
            });

            const data = await response.json();
            
            if (data.valid) {
                this.setStatus('Syntax is valid!', 'success');
                this.displayValidationSuccess();
            } else {
                this.setStatus('Syntax errors found', 'error');
                this.displayValidationErrors(data.errors);
            }
            
        } catch (error) {
            console.error('Validation error:', error);
            this.setStatus('Failed to connect to compiler API', 'error');
        }
    }

    displayResults(data) {
        // Display execution results if available
        if (data.execution) {
            this.displayExecutionResults(data.execution);
        }
        
        // Display Python output
        const pythonOutput = document.getElementById('pythonOutput');
        pythonOutput.innerHTML = `<code class="language-python">${this.escapeHtml(data.python_code)}</code>`;
        Prism.highlightElement(pythonOutput.querySelector('code'));

        // Display tokens
        this.displayTokens(data.tokens);

        // Display AST
        const astOutput = document.getElementById('astOutput');
        astOutput.innerHTML = `<code>${this.escapeHtml(data.ast)}</code>`;

        // Clear errors and show success
        const errorsOutput = document.getElementById('errorsOutput');
        errorsOutput.innerHTML = '<div class="success-message">✓ Compilation completed successfully!</div>';

        // Switch to execution tab if execution results are available, otherwise output tab
        if (data.execution) {
            this.switchTab('execution');
        } else {
            this.switchTab('output');
        }
    }

    displayExecutionResults(executionData) {
        const executionOutput = document.getElementById('executionOutput');
        
        if (!executionData.success) {
            executionOutput.innerHTML = `
                <div class="execution-section">
                    <h4>❌ Execution Failed</h4>
                    <div class="error-message">${this.escapeHtml(executionData.error || 'Unknown error')}</div>
                </div>
            `;
            return;
        }
        
        let html = '';
        
        // Program output section (print statements)
        if (executionData.print_output && executionData.print_output.length > 0) {
            html += '<div class="execution-section">';
            html += '<h4>📺 Program Output</h4>';
            html += '<div class="print-output">';
            executionData.print_output.forEach(output => {
                html += `<div class="output-line">${this.escapeHtml(output)}</div>`;
            });
            html += '</div>';
            html += '</div>';
        }
        
        // Final variables section
        html += '<div class="execution-section">';
        html += '<h4>📊 Final Variable Values</h4>';
        
        const variables = executionData.final_variables;
        if (variables && Object.keys(variables).length > 0) {
            html += '<table class="variable-table">';
            html += '<thead><tr><th>Variable</th><th>Type</th><th>Value</th></tr></thead>';
            html += '<tbody>';
            
            for (const [name, value] of Object.entries(variables)) {
                const type = typeof value === 'number' ? 'int' : 'bool';
                html += `<tr>`;
                html += `<td>${this.escapeHtml(name)}</td>`;
                html += `<td>${type}</td>`;
                html += `<td>${this.escapeHtml(String(value))}</td>`;
                html += `</tr>`;
            }
            
            html += '</tbody></table>';
        } else {
            html += '<p>No variables defined</p>';
        }
        html += '</div>';
        
        // Execution log section
        if (executionData.execution_log && executionData.execution_log.length > 0) {
            html += '<div class="execution-section">';
            html += '<h4>📝 Execution Log</h4>';
            html += '<div class="execution-log">';
            html += executionData.execution_log.map(log => this.escapeHtml(log)).join('\n');
            html += '</div>';
            html += '</div>';
        }
        
        executionOutput.innerHTML = html;
        
        // Switch to execution tab
        this.switchTab('execution');
    }

    displayExecutionErrors(data) {
        const executionOutput = document.getElementById('executionOutput');
        
        let html = '<div class="execution-section">';
        html += '<h4>❌ Execution Failed</h4>';
        
        if (data.errors && data.errors.length > 0) {
            data.errors.forEach(error => {
                html += `<div class="error-message">${this.escapeHtml(error)}</div>`;
            });
        }
        
        // Show execution log if available
        if (data.execution_log && data.execution_log.length > 0) {
            html += '<h4>📝 Execution Log (up to failure)</h4>';
            html += '<div class="execution-log">';
            html += data.execution_log.map(log => this.escapeHtml(log)).join('\n');
            html += '</div>';
        }
        
        html += '</div>';
        executionOutput.innerHTML = html;
        
        // Switch to execution tab
        this.switchTab('execution');
    }

    displayTokens(tokens) {
        const tokensOutput = document.getElementById('tokensOutput');
        
        if (!tokens || tokens.length === 0) {
            tokensOutput.innerHTML = '<p class="placeholder">No tokens generated</p>';
            return;
        }

        const tokenElements = tokens.map(token => {
            const className = this.getTokenClassName(token.type);
            return `<span class="token ${className}" title="Line ${token.line}, Column ${token.column}">${this.escapeHtml(token.value)}</span>`;
        });

        tokensOutput.innerHTML = tokenElements.join('');
    }

    getTokenClassName(tokenType) {
        const typeMap = {
            'LET': 'token-KEYWORD',
            'IF': 'token-KEYWORD',
            'ELSE': 'token-KEYWORD',
            'TRUE': 'token-BOOLEAN',
            'FALSE': 'token-BOOLEAN',
            'INT_TYPE': 'token-TYPE',
            'BOOL_TYPE': 'token-TYPE',
            'IDENTIFIER': 'token-IDENTIFIER',
            'INTEGER': 'token-INTEGER',
            'PLUS': 'token-OPERATOR',
            'MINUS': 'token-OPERATOR',
            'MULTIPLY': 'token-OPERATOR',
            'DIVIDE': 'token-OPERATOR',
            'ASSIGN': 'token-OPERATOR',
            'EQUALS': 'token-OPERATOR',
            'NOT_EQUALS': 'token-OPERATOR',
            'LESS_THAN': 'token-OPERATOR',
            'GREATER_THAN': 'token-OPERATOR',
            'LPAREN': 'token-PUNCTUATION',
            'RPAREN': 'token-PUNCTUATION',
            'LBRACE': 'token-PUNCTUATION',
            'RBRACE': 'token-PUNCTUATION',
            'SEMICOLON': 'token-PUNCTUATION',
            'COLON': 'token-PUNCTUATION'
        };
        return typeMap[tokenType] || 'token-OTHER';
    }

    displayErrors(data) {
        const errorsOutput = document.getElementById('errorsOutput');
        
        if (!data.errors || data.errors.length === 0) {
            errorsOutput.innerHTML = '<p class="placeholder">No errors</p>';
            return;
        }

        const errorElements = data.errors.map(error => 
            `<div class="error-message">${this.escapeHtml(error)}</div>`
        );

        errorsOutput.innerHTML = errorElements.join('');
        
        // Switch to errors tab
        this.switchTab('errors');
    }

    displayValidationSuccess() {
        const errorsOutput = document.getElementById('errorsOutput');
        errorsOutput.innerHTML = '<div class="success-message">✓ Syntax validation passed!</div>';
        this.switchTab('errors');
    }

    displayValidationErrors(errors) {
        const errorsOutput = document.getElementById('errorsOutput');
        
        const errorElements = errors.map(error => 
            `<div class="error-message">${this.escapeHtml(error)}</div>`
        );

        errorsOutput.innerHTML = errorElements.join('');
        this.switchTab('errors');
    }

    displayNetworkError(error) {
        const errorsOutput = document.getElementById('errorsOutput');
        errorsOutput.innerHTML = `
            <div class="error-message">
                Failed to connect to the compiler API. Please make sure:
                <br>• The backend server is running on localhost:5000
                <br>• Flask dependencies are installed
                <br>• CORS is properly configured
            </div>
        `;
        this.switchTab('errors');
    }

    copyOutput() {
        const pythonCode = document.getElementById('pythonOutput').textContent;
        
        if (pythonCode && pythonCode !== '# Generated Python code will appear here...') {
            navigator.clipboard.writeText(pythonCode).then(() => {
                const copyBtn = document.getElementById('copyBtn');
                const originalHTML = copyBtn.innerHTML;
                copyBtn.innerHTML = '<i class="fas fa-check"></i> Copied!';
                
                setTimeout(() => {
                    copyBtn.innerHTML = originalHTML;
                }, 2000);
            }).catch(err => {
                console.error('Failed to copy text: ', err);
            });
        }
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize the application when the DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new MyLangCompiler();
});

// Health check on page load
fetch('http://localhost:5000/health')
    .then(response => response.json())
    .then(data => {
        console.log('Backend API Status:', data);
    })
    .catch(error => {
        console.warn('Backend API not available:', error);
        document.getElementById('status').textContent = 'Backend API not available - please start the Flask server';
        document.getElementById('status').className = 'status error';
    });
