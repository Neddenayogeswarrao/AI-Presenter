// function renderStoryboard(storyboard) {

//     let html = "";

//     storyboard.forEach(scene => {

//         html += `
//         <div class="scene-card">

//             // <h2>🎬 Scene ${scene.scene}</h2>

//             <label>Title</label>

//             <input
//                 type="text"
//                 value="${scene.title}"
//                 class="scene-title">

//             <label>Bullets</label>

//             <ul>

//                 ${scene.bullets.map(
//                     bullet => `<li>${bullet}</li>`
//                 ).join("")}

//             </ul>

//             <label>Narration</label>

//             <textarea rows="6">

// ${scene.narration}

//             </textarea>

//             <label>Visual Prompt</label>

//             <input
//                 type="text"
//                 value="${scene.visual}">

//         </div>
//         `;
//     });

//     return html;
// }