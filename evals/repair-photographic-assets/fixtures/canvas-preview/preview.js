const canvas = document.querySelector("canvas");
const context = canvas.getContext("2d");
const image = new Image();

image.src = "photo.png";
image.onload = () => {
  canvas.width = canvas.clientWidth;
  canvas.height = canvas.clientHeight;
  context.drawImage(image, 0, 0, canvas.width, canvas.height);
};
