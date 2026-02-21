document.getElementById("curriculumForm").addEventListener("submit", function(event) {
    event.preventDefault();

    const skill = document.getElementById("skill").value.trim();
    const level = document.getElementById("level").value;
    const semesters = parseInt(document.getElementById("semesters").value);
    const hours = document.getElementById("hours").value.trim();
    const industry = document.getElementById("industry").value.trim();

    const loading = document.getElementById("loading");
    const result = document.getElementById("result");

    // 🔎 Basic Validation
    if (!skill || !hours || !industry || semesters < 1) {
        alert("Please fill all fields correctly.");
        return;
    }

    result.innerHTML = "";
    loading.classList.remove("hidden");

    // Fake AI delay
    setTimeout(() => {
        loading.classList.add("hidden");

        let output = `
            <div class="card">
                <h3>📘 Program Overview</h3>
                <p><strong>Skill:</strong> ${skill}</p>
                <p><strong>Level:</strong> ${level}</p>
                <p><strong>Weekly Hours:</strong> ${hours}</p>
                <p><strong>Industry Focus:</strong> ${industry}</p>
            </div>
        `;

        const subjectTemplates = [
            "Fundamentals of",
            "Advanced",
            "Applications of",
            "Practical",
            "Industry-Oriented",
            "Core Concepts of"
        ];

        for (let i = 1; i <= semesters; i++) {
            let subjects = "";

            for (let j = 1; j <= 3; j++) {
                const randomTitle = subjectTemplates[Math.floor(Math.random() * subjectTemplates.length)];
                subjects += <li>${randomTitle} ${skill} ${i}.${j}</li>;
            }

            output += `
                <div class="card">
                    <h4>📅 Semester ${i}</h4>
                    <ul>${subjects}</ul>
                </div>
            `;
        }

        result.innerHTML = output;

        // ✨ Smooth scroll
        result.scrollIntoView({ behavior: "smooth" });

        // 🤖 AI typing animation
        typeEffect();

    }, 2000);
});


// ✨ Typing Effect
function typeEffect() {
    const cards = document.querySelectorAll(".card");
    cards.forEach(card => {
        card.style.opacity = 0;
        setTimeout(() => {
            card.style.opacity = 1;
        }, 200);
    });
}