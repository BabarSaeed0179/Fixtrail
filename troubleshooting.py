
# I use named fields so each rule value is easy to identify.
CATEGORIES = {
    # I define Wi-Fi questions and which answers activate each rule.
    "Wi-Fi": {
        "questions": [
            "Can you see the Wi-Fi network?",
            "Can another device connect to the Wi-Fi?",
            "Have you restarted the router?",
            "Have you tried disconnecting and reconnecting to the Wi-Fi network?",
        ],
        "rules": [
            {
                "question_number": 1,
                "expected_answer": "No",
                "diagnosis": "Router or Wi-Fi availability problem",
                "weight": 50,
                "solution": "Check that the router is powered on and restart it.",
            },
            {
                "question_number": 2,
                "expected_answer": "No",
                "diagnosis": "Router or internet connection problem",
                "weight": 40,
                "solution": (
                    "Restart the router and check whether other devices "
                    "can access the internet."
                ),
            },
            {
                "question_number": 3,
                "expected_answer": "No",
                "diagnosis": "Router may need restarting",
                "weight": 20,
                "solution": "Turn the router off, wait 30 seconds, and turn it back on.",
            },
            {
                "question_number": 4,
                "expected_answer": "No",
                "diagnosis": "Device Wi-Fi connection problem",
                "weight": 45,
                "solution": (
                    "Forget the Wi-Fi network on your device, then "
                    "reconnect with the correct password."
                ),
            },
        ],
    },
    # I connect printer checks to likely causes and suggested fixes.
    "Printer": {
        "questions": [
            "Is the printer powered on?",
            "Is the printer connected to the computer?",
            "Does the printer have paper and ink?",
            "Is the correct printer selected on the computer?",
        ],
        "rules": [
            {
                "question_number": 1,
                "expected_answer": "No",
                "diagnosis": "Printer power problem",
                "weight": 70,
                "solution": "Check the power cable and turn the printer on.",
            },
            {
                "question_number": 2,
                "expected_answer": "No",
                "diagnosis": "Printer connection problem",
                "weight": 70,
                "solution": "Check the USB or network connection and reconnect the printer.",
            },
            {
                "question_number": 3,
                "expected_answer": "No",
                "diagnosis": "Printer paper or ink problem",
                "weight": 70,
                "solution": "Check the paper tray and replace the ink or toner if required.",
            },
            {
                "question_number": 4,
                "expected_answer": "No",
                "diagnosis": "Incorrect printer selected",
                "weight": 60,
                "solution": "Select the correct printer in the print settings and try again.",
            },
        ],
    },
    # I use these checks to identify common performance problems.
    "Slow Computer": {
        "questions": [
            "Does the computer take a long time to start?",
            "Are many programs running at the same time?",
            "Is the computer storage almost full?",
            "Is an update or scan running in the background?",
        ],
        "rules": [
            {
                "question_number": 1,
                "expected_answer": "Yes",
                "diagnosis": "Startup performance problem",
                "weight": 60,
                "solution": "Reduce unnecessary startup applications and restart the computer.",
            },
            {
                "question_number": 2,
                "expected_answer": "Yes",
                "diagnosis": "Too many programs running",
                "weight": 70,
                "solution": (
                    "Close unnecessary programs and check Task Manager "
                    "for high resource usage."
                ),
            },
            {
                "question_number": 3,
                "expected_answer": "Yes",
                "diagnosis": "Low storage space",
                "weight": 70,
                "solution": "Delete unnecessary files and applications to free storage space.",
            },
            {
                "question_number": 4,
                "expected_answer": "Yes",
                "diagnosis": "Background task affecting performance",
                "weight": 60,
                "solution": (
                    "Allow the update or scan to finish, then check "
                    "the computer's speed again."
                ),
            },
        ],
    },
    # I match login answers to likely account problems.
    "Login": {
        "questions": [
            "Are you entering the correct username?",
            "Did you recently change your password?",
            "Is your account locked?",
            "Is Caps Lock turned off when you enter your password?",
        ],
        "rules": [
            {
                "question_number": 1,
                "expected_answer": "No",
                "diagnosis": "Incorrect username",
                "weight": 70,
                "solution": "Check the username and try logging in again.",
            },
            {
                "question_number": 2,
                "expected_answer": "Yes",
                "diagnosis": "Recently changed password",
                "weight": 70,
                "solution": "Use your new password and make sure Caps Lock is not enabled.",
            },
            {
                "question_number": 3,
                "expected_answer": "Yes",
                "diagnosis": "Account lockout",
                "weight": 80,
                "solution": "Contact the system administrator to unlock the account.",
            },
            {
                "question_number": 4,
                "expected_answer": "No",
                "diagnosis": "Caps Lock is affecting the password",
                "weight": 60,
                "solution": "Turn off Caps Lock and enter your password again.",
            },
        ],
    },
}
#  I compare the answers with built in and administrator added rules.
def analyze_answers(category, answers, custom_rules=None):
    if category not in CATEGORIES:
        raise ValueError("Choose a valid category.")

    questions = CATEGORIES[category]["questions"]
    custom_rules = custom_rules or []
    if len(answers) != len(questions) + len(custom_rules):
        raise ValueError("Please answer every question.")

    if any(answer not in ("Yes", "No") for answer in answers):
        raise ValueError("Please answer every question with Yes or No.")

    # I collect the built in rules activated by the user answers.
    matching_rules = []
    for rule in CATEGORIES[category]["rules"]:
        answer_position = rule["question_number"] - 1
        if answers[answer_position] == rule["expected_answer"]:
            matching_rules.append(rule)

    # I check answers to added questions after the built in questions.
    for index, rule in enumerate(custom_rules):
        answer_position = len(questions) + index
        if answers[answer_position] == rule["expected_answer"]:
            matching_rules.append(rule)

    if not matching_rules:
        return (
            "No clear problem identified",
            0.0,
            "Try restarting the device and checking the basic connections.",
        )

    # I select the highest weight; a tie keeps the first matching rule.
    selected_rule = max(matching_rules, key=lambda rule: rule["weight"])
    total_weight = sum(rule["weight"] for rule in matching_rules)
    score = round(selected_rule["weight"] / total_weight * 100, 2)
    return selected_rule["diagnosis"], score, selected_rule["solution"]
