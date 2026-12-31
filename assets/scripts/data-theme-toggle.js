function getSystemTheme(localTheme, systemSettingDark) {
    if (localTheme) return localTheme;
    return systemSettingDark.matches ? "dark" : "light";
}

function updateButton({ buttonElement, theme }) {
    const sun = buttonElement.querySelector("#sun");
    const moon = buttonElement.querySelector("#moon");
    const warm = buttonElement.querySelector("#warm");

    sun.classList.toggle("hidden", theme != "light");
    moon.classList.toggle("hidden", theme != "dark");
    warm.classList.toggle("hidden", theme != "warm");

    buttonElement.setAttribute(
        "aria-label", 
        theme == "dark" ? "Toggle light mode" :
        theme == "light" ? "Toggle warm mode" :
        "Toggle light mode"
    );
}

function updateThemeOnHtmlElement({ theme }) {
    document.documentElement.setAttribute("data-theme", theme);
}

function updatePictureElements(theme) {
    document.querySelectorAll("picture img").forEach(img => {
        const basePath = img.getAttribute("src").replace(/-(light|dark)\.png$/, "");
        const pictureTheme = theme == "dark" ? "dark" : "light";
        img.src = `${basePath}-${pictureTheme}.png`;
    });
}

function updateCodeTheme(theme) {
    const lightLink = document.getElementById("light-code");
    const darkLink = document.getElementById("dark-code");

    darkLink.disabled = theme === "dark" ? false : true;
    lightLink.disabled = theme == "dark" ? true : false;

    hljs.highlightAll();
}


const button = document.querySelector(".toggle-button");
const localTheme = localStorage.getItem("theme");
const systemSettingDark = window.matchMedia("(prefers-color-scheme: dark)");

let currentTheme = getSystemTheme(localTheme, systemSettingDark);

updateButton({ buttonElement: button, theme: currentTheme });
updateThemeOnHtmlElement({ theme: currentTheme });
updatePictureElements(currentTheme);
updateCodeTheme(currentTheme);

button.addEventListener("click", (event) => {
    const newTheme = currentTheme == "dark" ? "light" : currentTheme == "light" ? "warm" : "dark";

    localStorage.setItem("theme", newTheme);
    updateButton({ buttonElement: button, theme: newTheme });
    updateThemeOnHtmlElement({ theme: newTheme });
    updatePictureElements(newTheme);
    updateCodeTheme(newTheme);
    currentTheme = newTheme;
});
