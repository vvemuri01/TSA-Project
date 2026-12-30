// Show the signed-in username next to the Account button
fetch("/me")
  .then(response => response.json())
  .then(data => {
    const label = document.createElement("span");
    label.textContent = data.username ? "Signed in: " + data.username : "Not signed in";
    label.style.color = "white";
    document.querySelector(".account").before(label);
  });