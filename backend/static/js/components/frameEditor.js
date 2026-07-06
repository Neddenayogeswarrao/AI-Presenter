// function renderFrames(frames){

//     let html="";

//     frames.forEach(frame=>{

//         html+=`

// <div class="frame-card">

// <div class="frame-toolbar">

// <h3>🎬 Frame ${frame.id}</h3>

// <button>Edit</button>

// </div>

// <label>Title</label>

// <input
// class="frame-title"
// value="${frame.title}">

// <label>Bullets</label>

// <ul>

// ${frame.bullets.map(x=>`<li>${x}</li>`).join("")}

// </ul>

// <label>Narration</label>

// <textarea rows="5">

// ${frame.narration}

// </textarea>

// </div>

// `;

//     });

//     return html;

// }