function updateFontButton({ buttonElement, current }) {
    const font = buttonElement.querySelector("#font");
    font.classList.toggle("serif", current === "serif");
    font.classList.toggle("sans-serif", current === "sans-serif");
    buttonElement.setAttribute(
        "aria-label",
        current === "serif" ? "Toggle serif font" 
        : "Toggle sans-serif font"
    );
}

function updateFontOnHtmlElement({ font }) {
    document.documentElement.setAttribute("font-theme", font);
}

const fontButton = document.querySelector(".font-toggle-button");
const localFont = localStorage.getItem("font");
let currentFont = localFont;

updateFontButton({ buttonElement: fontButton, current: currentFont });
updateFontOnHtmlElement({ font: currentFont });

fontButton.addEventListener("click", (event) => {
    const newFont = currentFont == "serif" ? "sans-serif" : "serif";

    localStorage.setItem("font", newFont);
    updateFontButton({ buttonElement: fontButton, current: newFont });
    updateFontOnHtmlElement({ font: newFont });
    currentFont = newFont;
});
