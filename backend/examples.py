# MyLang Programming Language Examples
# These examples demonstrate the features of the MyLang compiler and execution engine

EXAMPLES = {
    "Basic Variables": {
        "title": "Basic Variables and Arithmetic",
        "code": """int x = 10;
int y = 20;
int sum = x + y;
int product = x * y;
print(sum);
print(product);""",
        "description": "Demonstrates variable declaration, arithmetic operations, and printing results."
    },

    "Boolean Logic": {
        "title": "Boolean Variables and Logic",
        "code": """bool isTrue = true;
bool isFalse = false;
bool result = isTrue && isFalse;
bool orResult = isTrue || isFalse;
print(result);
print(orResult);""",
        "description": "Shows boolean variable declarations, logical operations, and printing boolean results."
    },

    "Comparisons": {
        "title": "Comparison Operations", 
        "code": """int a = 15;
int b = 25;
bool greater = a > b;
bool equal = a == b;
bool lessOrEqual = a <= b;""",
        "description": "Demonstrates comparison operators returning boolean results."
    },

    "Complex Expression": {
        "title": "Complex Mathematical Expression",
        "code": """int x = 5;
int y = 10;
int z = 3;
int result = (x + y) * z - x;
bool isPositive = result > 0;""",
        "description": "Shows complex expressions with operator precedence."
    },

    "Conditional Logic": {
        "title": "If-Else Conditional Statements",
        "code": """int score = 85;
bool passed = false;

if (score >= 60) {
    passed = true;
} else {
    passed = false;
}

int grade = 0;
if (score >= 90) {
    grade = 4;
} else {
    if (score >= 80) {
        grade = 3;
    } else {
        grade = 2;
    }
}""",
        "description": "Demonstrates conditional statements with if-else blocks."
    },

    "Nested Conditions": {
        "title": "Nested Conditional Logic",
        "code": """int temperature = 25;
bool isCold = false;
bool isHot = false;
bool isComfortable = false;

if (temperature < 10) {
    isCold = true;
} else {
    if (temperature > 30) {
        isHot = true;
    } else {
        isComfortable = true;
    }
}""",
        "description": "Shows nested if-else statements for complex decision making."
    },

    "Print Demo": {
        "title": "Print Statement Demonstration",
        "code": """int age = 25;
bool isAdult = age >= 18;

print(age);
print(isAdult);

if (isAdult) {
    print(100);
} else {
    print(0);
}

int result = age * 2;
print(result);""",
        "description": "Demonstrates print statements with variables, conditionals, and expressions."
    },

    "Calculator": {
        "title": "Simple Calculator Logic",
        "code": """int num1 = 15;
int num2 = 4;

int addition = num1 + num2;
int subtraction = num1 - num2;
int multiplication = num1 * num2;
int division = num1 / num2;
int modulus = num1 % num2;

bool isEven = (num1 % 2) == 0;
bool isGreater = num1 > num2;""",
        "description": "Demonstrates all arithmetic operations and modulus."
    },

    "Variable Updates": {
        "title": "Variable Reassignment",
        "code": """int counter = 0;
counter = counter + 1;
counter = counter * 2;

bool flag = false;
flag = true;
flag = !flag;

int x = 10;
int y = x;
x = y + 5;""",
        "description": "Shows how variables can be reassigned with new values."
    },

    "Logic Gates": {
        "title": "Boolean Logic Gates Simulation",
        "code": """bool input1 = true;
bool input2 = false;

// AND gate
bool andGate = input1 && input2;

// OR gate  
bool orGate = input1 || input2;

// NOT gate
bool notInput1 = !input1;
bool notInput2 = !input2;

// NAND gate
bool nandGate = !(input1 && input2);

// NOR gate
bool norGate = !(input1 || input2);""",
        "description": "Simulates digital logic gates using boolean operations."
    },

    "Comprehensive": {
        "title": "Comprehensive Example",
        "code": """// Comprehensive MyLang program demonstration
int width = 10;
int height = 15;
int area = width * height;
int perimeter = 2 * (width + height);

bool isSquare = width == height;
bool isLargeArea = area > 100;

if (isSquare) {
    int side = width;
} else {
    bool isWide = width > height;
    if (isWide) {
        int ratio = width / height;
    } else {
        int ratio = height / width;
    }
}

// Final calculations
int totalValue = area + perimeter;
bool isSignificant = totalValue > 200;""",
        "description": "A comprehensive example showcasing all MyLang features together."
    }
}

def get_example(name):
    """Get a specific example by name."""
    return EXAMPLES.get(name, None)

def get_all_examples():
    """Get all available examples."""
    return EXAMPLES

def get_example_names():
    """Get list of all example names."""
    return list(EXAMPLES.keys())
