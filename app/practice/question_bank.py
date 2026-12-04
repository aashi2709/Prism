
QUESTION_BANK = {
    "MATH-C4-QUADRATIC-FORM": [
        {
            "id": "qf_01",
            "question": "Write 3x² - 5x + 2 = 0 in standard quadratic form and identify a, b and c.",
            "answer": "a=3, b=-5, c=2",
            "accepted_answers": ["a=3,b=-5,c=2", "3,-5,2"],
            "explanation": "The standard form is ax² + bx + c = 0. Comparing coefficients gives a = 3, b = -5 and c = 2.",
            "difficulty": "easy",
        },
        {
            "id": "qf_02",
            "question": "Identify the coefficients a, b and c in 2x² + 7x - 4 = 0.",
            "answer": "a=2, b=7, c=-4",
            "accepted_answers": ["a=2,b=7,c=-4", "2,7,-4"],
            "explanation": "Comparing with ax² + bx + c = 0 gives a = 2, b = 7 and c = -4.",
            "difficulty": "easy",
        },
        {
            "id": "qf_03",
            "question": "Is 5x² - 3x = 0 a quadratic equation? State its constant term.",
            "answer": "Yes, c=0",
            "accepted_answers": ["yes,c=0", "yes,0", "yes c=0", "yes 0"],
            "explanation": "It can be written as 5x² - 3x + 0 = 0. Since the coefficient of x² is non-zero, it is quadratic.",
            "difficulty": "easy",
        },
    ],

    "MATH-C4-FACTORIZATION": [
        {
            "id": "fac_01",
            "question": "Solve x² - 5x + 6 = 0 by factorisation.",
            "answer": "x=2 or x=3",
            "accepted_answers": ["x=2 or x=3", "x=2,x=3", "2,3", "x=3 or x=2"],
            "explanation": "Factorise as (x - 2)(x - 3) = 0. Therefore x = 2 or x = 3.",
            "difficulty": "easy",
        },
        {
            "id": "fac_02",
            "question": "Solve x² - 7x + 12 = 0 by factorisation.",
            "answer": "x=3 or x=4",
            "accepted_answers": ["x=3 or x=4", "x=3,x=4", "3,4", "x=4 or x=3"],
            "explanation": "Factorise as (x - 3)(x - 4) = 0. Therefore x = 3 or x = 4.",
            "difficulty": "easy",
        },
        {
            "id": "fac_03",
            "question": "Solve x² + x - 12 = 0 by factorisation.",
            "answer": "x=3 or x=-4",
            "accepted_answers": ["x=3 or x=-4", "x=3,x=-4", "3,-4", "x=-4 or x=3"],
            "explanation": "Factorise as (x + 4)(x - 3) = 0. Therefore x = -4 or x = 3.",
            "difficulty": "medium",
        },
    ],

    "MATH-C4-ROOTS": [
        {
            "id": "root_01",
            "question": "Find the roots of x² - 9 = 0.",
            "answer": "x=3 or x=-3",
            "accepted_answers": ["x=3 or x=-3", "x=3,x=-3", "3,-3", "x=-3 or x=3"],
            "explanation": "x² = 9, so x = ±3.",
            "difficulty": "easy",
        },
        {
            "id": "root_02",
            "question": "Find the roots of x² - 4x + 4 = 0.",
            "answer": "x=2, repeated root",
            "accepted_answers": ["x=2", "2", "x=2 repeated root", "2,2"],
            "explanation": "Factorise as (x - 2)² = 0. Both roots are equal to 2.",
            "difficulty": "easy",
        },
        {
            "id": "root_03",
            "question": "Find the roots of x² + 2x - 8 = 0.",
            "answer": "x=2 or x=-4",
            "accepted_answers": ["x=2 or x=-4", "x=2,x=-4", "2,-4", "x=-4 or x=2"],
            "explanation": "Factorise as (x + 4)(x - 2) = 0. The roots are -4 and 2.",
            "difficulty": "medium",
        },
    ],

    "MATH-C4-DISCRIMINANT": [
        {
            "id": "disc_01",
            "question": "Find the discriminant of x² - 5x + 6 = 0.",
            "answer": "D=1",
            "accepted_answers": ["d=1", "1"],
            "explanation": "D = b² - 4ac = (-5)² - 4(1)(6) = 25 - 24 = 1.",
            "difficulty": "easy",
        },
        {
            "id": "disc_02",
            "question": "Determine the nature of roots of x² - 4x + 4 = 0.",
            "answer": "Real and equal roots",
            "accepted_answers": ["real and equal roots", "real equal roots", "equal real roots"],
            "explanation": "D = (-4)² - 4(1)(4) = 0. When D = 0, the roots are real and equal.",
            "difficulty": "easy",
        },
        {
            "id": "disc_03",
            "question": "Determine the nature of roots of x² + x + 1 = 0.",
            "answer": "No real roots",
            "accepted_answers": ["no real roots", "not real", "imaginary roots", "non real roots"],
            "explanation": "D = 1² - 4(1)(1) = -3. Since D is negative, there are no real roots.",
            "difficulty": "medium",
        },
    ],

    "MATH-C4-QUADRATIC-FORMULA": [
        {
            "id": "formula_01",
            "question": "State the quadratic formula for ax² + bx + c = 0.",
            "answer": "x=(-b±√(b²-4ac))/(2a)",
            "accepted_answers": ["x=(-b±√(b²-4ac))/(2a)", "minus b plus or minus square root b squared minus 4ac over 2a"],
            "explanation": "The quadratic formula is x = [-b ± √(b² - 4ac)] / 2a.",
            "difficulty": "easy",
        },
        {
            "id": "formula_02",
            "question": "Solve x² - 5x + 6 = 0 using the quadratic formula.",
            "answer": "x=2 or x=3",
            "accepted_answers": ["x=2 or x=3", "x=2,x=3", "2,3", "x=3 or x=2"],
            "explanation": "Here a = 1, b = -5 and c = 6. Substitution gives x = [5 ± √1]/2, so x = 2 or x = 3.",
            "difficulty": "medium",
        },
        {
            "id": "formula_03",
            "question": "Solve x² - 4x + 1 = 0 using the quadratic formula. Give your answer in simplified surd form.",
            "answer": "x=2±√3",
            "accepted_answers": ["x=2±√3", "2±sqrt(3)", "2+sqrt(3),2-sqrt(3)"],
            "explanation": "Using a = 1, b = -4 and c = 1 gives x = [4 ± √12]/2 = 2 ± √3.",
            "difficulty": "medium",
        },
    ],

    "MATH-C4-SITUATIONAL-PROBLEMS": [
        {
            "id": "situ_01",
            "question": "The product of two consecutive positive integers is 56. Find the integers.",
            "answer": "7 and 8",
            "accepted_answers": ["7 and 8", "7,8", "8 and 7", "8,7"],
            "explanation": "Let the integers be x and x + 1. Then x(x + 1) = 56, so x² + x - 56 = 0. Factorising gives (x - 7)(x + 8) = 0. The positive integers are 7 and 8.",
            "difficulty": "medium",
        },
        {
            "id": "situ_02",
            "question": "The square of a number is 49. Find the possible values of the number.",
            "answer": "7 and -7",
            "accepted_answers": ["7 and -7", "7,-7", "-7 and 7", "-7,7"],
            "explanation": "Let the number be x. Then x² = 49, so x² - 49 = 0. Hence x = 7 or x = -7.",
            "difficulty": "easy",
        },
        {
            "id": "situ_03",
            "question": "The area of a rectangle is 48 cm². Its length is 2 cm more than its breadth. Find its dimensions.",
            "answer": "6 cm and 8 cm",
            "accepted_answers": ["6 cm and 8 cm", "6,8", "8 cm and 6 cm", "8,6"],
            "explanation": "Let breadth be x and length be x + 2. Then x(x + 2) = 48, giving x² + 2x - 48 = 0. Factorising gives (x + 8)(x - 6) = 0. The positive breadth is 6 cm and length is 8 cm.",
            "difficulty": "medium",
        },
    ],
}


def get_questions(concept_code: str):
    """Return the question set for a registered concept."""
    return QUESTION_BANK.get(concept_code, [])


def get_question(concept_code: str, question_id: str):
    """Return one question by its ID."""
    for question in get_questions(concept_code):
        if question["id"] == question_id:
            return question
    return None
