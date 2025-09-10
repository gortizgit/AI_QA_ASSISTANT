from ai_modules.test_generator import generate_test_case

if __name__ == "__main__":
    description = "The user should be able to log in with valid credentials"
    # Usar plantilla estable
    test_code = generate_test_case(description, prefer_template=True)

    print("\n✅ Generated Test Case:\n")
    print(test_code)

    with open("tests/generated_test.py", "w", encoding="utf-8") as f:
        f.write(test_code)

    print("\n💾 Test case saved to 'tests/generated_test.py'")
