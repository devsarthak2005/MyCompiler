# MyLang Programming Language Compiler

A complete compiler and execution engine for the custom **MyLang** programming language, built with Python and featuring a modern web-based IDE with print statement support.

![MyLang Compiler](https://img.shields.io/badge/MyLang-Compiler-blue.svg)
![Python](https://img.shields.io/badge/Python-3.7+-green.svg)
![Flask](https://img.shields.io/badge/Flask-Backend-red.svg)
![JavaScript](https://img.shields.io/badge/JavaScript-Frontend-yellow.svg)

## 🚀 Features

### 🔤 Language Features
- **Data Types**: `int` and `bool`
- **Variable Declarations**: `int x = 10;` and `bool flag = true;`
- **Print Statements**: `print(value);` - output any expression
- **Arithmetic Operations**: `+`, `-`, `*`, `/`, `%`
- **Comparison Operations**: `>`, `<`, `>=`, `<=`, `==`, `!=`
- **Logical Operations**: `&&`, `||`, `!`
- **Conditional Statements**: `if-else` blocks with full nesting support
- **Variable Assignment**: `x = x + 1;`

### 🔧 Compiler Pipeline
1. **Lexical Analysis**: Tokenizes source code
2. **Syntax Analysis**: Builds Abstract Syntax Tree (AST)
3. **Semantic Analysis**: Type checking and variable validation
4. **Code Generation**: Converts to Python code
5. **Execution Engine**: Directly executes MyLang programs

### 🎨 Web Interface
- **Modern UI**: Clean, responsive design with syntax highlighting
- **Live Compilation**: Real-time compilation and execution
- **Multiple Views**: Execution results, generated Python code, tokens, AST
- **Example Programs**: 10+ built-in examples to get started
- **Print Output**: Program output displayed prominently
- **Error Reporting**: Detailed error messages with line numbers

## 📁 Project Structure

```
mylang-compiler/
├── backend/                    # Python backend with Flask API
│   ├── lexer.py               # Lexical analyzer
│   ├── ast_nodes.py          # AST node definitions
│   ├── parser.py             # Syntax parser
│   ├── semantic_analyzer.py  # Semantic analysis
│   ├── code_generator.py     # Python code generator
│   ├── interpreter.py        # Execution engine
│   ├── examples.py           # Example programs
│   └── app.py                # Flask API server
├── frontend/src/              # Web frontend
│   ├── index.html            # Main web interface
│   ├── styles.css           # UI styles
│   └── app.js               # Frontend JavaScript
├── README.md                 # This file
├── LICENSE                   # MIT License
└── .gitignore               # Git ignore file
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.7+
- Modern web browser

### Install Dependencies
```bash
pip install flask flask-cors
```

### Start the Backend Server
```bash
cd backend
python app.py
```

The server will start on `http://localhost:5000` with the following endpoints:
- `GET /health` - Health check
- `POST /compile` - Compile MyLang code
- `POST /execute` - Execute MyLang code
- `POST /validate` - Validate syntax
- `GET /examples` - Get example programs

### Open the Web Interface
1. Open your web browser
2. Navigate to `frontend/src/index.html`
3. Start coding in MyLang!

## 💻 Usage Examples

### Basic Variables with Print Output
```mylang
int x = 10;
int y = 20;
int sum = x + y;
print(sum);        // Outputs: 30
bool isPositive = sum > 0;
print(isPositive); // Outputs: true
```

### Print Statements
```mylang
int age = 25;
print(age);        // Print variable value
print(100);        // Print literal value
print(age + 5);    // Print expression result
```

### Conditional Logic with Output
```mylang
int score = 85;
if (score > 90) {
    print(100);    // Excellent
} else {
    print(80);     // Good
}
```

### Complex Expressions
```mylang
int a = 15;
int b = 25;
bool result = (a + b) > 30 && a < b;
print(result);     // Outputs: true

if (result) {
    int difference = b - a;
    print(difference);  // Outputs: 10
} else {
    int sum = a + b;
    print(sum);
}
```

## 🎯 API Endpoints

### Execute Code
```bash
POST /execute
Content-Type: application/json

{
  "source_code": "int x = 10; print(x);"
}
```

**Response:**
```json
{
  "success": true,
  "execution_log": [
    "Starting program execution...",
    "Declared variable x with value 10",
    "Print: 10",
    "Program execution completed successfully"
  ],
  "final_variables": {
    "x": 10
  },
  "print_output": ["10"],
  "tokens": [...],
  "ast": "...",
  "python_code": "..."
}
```

### Get Examples
```bash
GET /examples
```

**Response:**
```json
{
  "examples": [
    {
      "name": "Basic Variables",
      "title": "Basic Variables and Arithmetic",
      "description": "Demonstrates variable declaration, arithmetic operations, and printing results.",
      "code": "int x = 10;\nint y = 20;\nprint(x + y);"
    }
  ]
}
```

## 🧪 Testing

The project includes several test files:

```bash
# Test basic functionality
python test_execution.py

# Test print statements
python simple_print_test.py

# Test comprehensive features
python demo_print.py
```

## 🎨 Web Interface Features

### Code Editor
- Syntax highlighting for MyLang
- Line numbers
- Auto-indentation
- Real-time compilation

### Results Display
1. **📺 Program Output** - Shows print statement results prominently
2. **📊 Final Variables** - Variable states in a formatted table
3. **📝 Execution Log** - Step-by-step program execution trace
4. **Generated Python** - View the converted Python code
5. **Tokens** - See the lexical analysis results
6. **AST** - View the abstract syntax tree
7. **Errors** - Compilation and runtime error details

### Example Programs
Choose from 10+ built-in examples:
- Basic Variables with Print
- Boolean Logic
- Print Demo
- Comparisons
- Complex Expressions
- Conditional Logic
- Nested Conditions
- Calculator
- Variable Updates
- Logic Gates
- Comprehensive Example

## 🔧 Architecture

### Compiler Pipeline
1. **Source Code** → **Lexer** → **Tokens**
2. **Tokens** → **Parser** → **AST**
3. **AST** → **Semantic Analyzer** → **Validated AST**
4. **Validated AST** → **Code Generator** → **Python Code**
5. **Validated AST** → **Interpreter** → **Execution Results**

### Key Components

- **Lexer**: Converts source code into tokens using regex patterns
- **Parser**: Builds AST using recursive descent parsing
- **Semantic Analyzer**: Validates types, variables, and program structure
- **Code Generator**: Translates AST to Python code
- **Interpreter**: Directly executes AST nodes with variable tracking and print output
- **Web Interface**: Provides user-friendly IDE experience

## 🎉 What's New - Print Statements!

This version includes **print statement support** that allows you to:
- **Print Variables**: `print(x);` - Display variable values
- **Print Expressions**: `print(x + y);` - Show calculation results  
- **Print Literals**: `print(42);` or `print(true);` - Output direct values
- **Print in Conditionals**: Use print statements inside if-else blocks
- **Visual Output**: Program output appears prominently in the web interface

### Print Statement Features:
```mylang
int number = 42;
bool flag = true;
print(number);     // Outputs: 42
print(flag);       // Outputs: true
print(number > 40); // Outputs: true
```

The execution results now show:
1. **📺 Program Output** - What your print statements display
2. **📊 Variable Values** - Final state of all variables  
3. **📝 Execution Log** - Step-by-step program execution

## 🚀 Getting Started

1. **Clone the repository**: 
   ```bash
   git clone https://github.com/yourusername/mylang-compiler.git
   cd mylang-compiler
   ```

2. **Install dependencies**: 
   ```bash
   pip install flask flask-cors
   ```

3. **Start the server**: 
   ```bash
   python backend/app.py
   ```

4. **Open the web interface**: Navigate to `frontend/src/index.html`

5. **Try examples**: Use the dropdown to load example programs

6. **Write your own**: Create programs with print statements!

**Ready to start programming in MyLang?** 🎯

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🎯 Future Enhancements

- [ ] Functions with parameters and return values
- [ ] Arrays and strings
- [ ] Loops (for, while)
- [ ] More data types
- [ ] Standard library functions
- [ ] Debugging tools
- [ ] Code formatting and linting

---

**Built with ❤️ for educational purposes to demonstrate compiler design and implementation concepts.**
