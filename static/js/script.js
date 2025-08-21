function generateRecommendations() {
    const button = document.getElementById('generateBtn');
    const loading = document.getElementById('loading');
    const initialRecommendations = document.getElementById('initialRecommendations');
    const dynamicRecommendations = document.getElementById('dynamicRecommendations');
    const error = document.getElementById('error');

    // Reset previous state
    error.classList.add('hidden');

    // Show loading state
    button.disabled = true;
    button.textContent = 'Generating...';
    loading.classList.remove('hidden');

    // Hide initial recommendations and show the dynamic one
    initialRecommendations.classList.add('hidden');
    dynamicRecommendations.classList.remove('hidden');
    dynamicRecommendations.innerHTML = ''; // Clear existing dynamic recommendations

    fetch('/recommendations_genre_search?force_refresh=true', {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' }
    })
    .then(response => {
      if (!response.ok) {
        throw new Error('Failed to fetch recommendations');
      }
      return response.json();
    })
    .then(data => {
      if (!data.tracks || data.tracks.length === 0) {
        showError('No recommendations found. Try listening to more music!');
        return;
      }
      displayRecommendations(data.tracks);
    })
    .catch(err => {
      console.error('Error:', err);
      showError('Failed to generate recommendations. Please try again.');
    })
    .finally(() => {
      button.disabled = false;
      button.textContent = 'Favourite Genre Recommendations';
      loading.classList.add('hidden');
    });
  }

function searchTopArtist(artistName) {
    const button = document.getElementById('generateBtn');
    const loading = document.getElementById('loading');
    const initialRecommendations = document.getElementById('initialRecommendations');
    const dynamicRecommendations = document.getElementById('dynamicRecommendations');
    const error = document.getElementById('error');

    // Reset previous state
    error.classList.add('hidden');
    dynamicRecommendations.innerHTML = '';
    initialRecommendations.classList.add('hidden');
    loading.classList.remove('hidden');
    button.disabled = true;
    button.textContent = `Searching "${artistName}"...`;

    fetch(`/recommendations_artist_search?force_refresh=true&artist=${encodeURIComponent(artistName)}`, {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' }
    })
    .then(response => {
      if (!response.ok) {
        throw new Error('Failed to fetch recommendations');
      }
      return response.json();
    })
    .then(data => {
      if (!data.tracks || data.tracks.length === 0) {
        showError(`No recommendations found for "${artistName}".`);
        return;
      }
      displayRecommendations(data.tracks);
    })
    .catch(err => {
      console.error('Error:', err);
      showError(`Failed to generate recommendations for "${artistName}". Please try again.`);
    })
    .finally(() => {
      button.disabled = false;
      button.textContent = 'Favourite Genre Recommendations';
      loading.classList.add('hidden');
    });
  }

function displayRecommendations(tracks) {
    const dynamicRecommendations = document.getElementById('dynamicRecommendations');
    dynamicRecommendations.innerHTML = ''; // Clear previous recommendations

    const limitedTracks = tracks.slice(0, 20);

    limitedTracks.forEach((track, index) => {
      const [title, spotifyUrl, track_id, imageUrl, saved] = track;
      let artist = 'Unknown Artist';
      let song = title;

      if (title.includes(' - ')) {
        [artist, song] = title.split(' - ', 2);
      }

      const songCard = document.createElement('div');
      songCard.className = 'bg-white rounded-xl shadow-lg hover:shadow-xl transform hover:scale-105 transition-all duration-300 fade-in overflow-hidden';
      songCard.style.animationDelay = `${index * 0.1}s`;
      const gradientClass = `gradient-${(index % 10) + 1}`;
      const isSavedClass = saved ? 'bg-green-500 hover:bg-green-600 text-white' : 'bg-blue-500 hover:bg-blue-600 text-white';
      const isSavedText = saved ? 'Saved' : 'Save 💾';
      songCard.innerHTML = `
  <div class="${gradientClass} h-48 flex items-center justify-center relative overflow-hidden">
    ${imageUrl
      ? `<img src="${imageUrl}" alt="${song}" class="w-full h-full object-cover absolute inset-0">`
      : `<span class="text-6xl opacity-90 drop-shadow-lg">🎵</span>`
    }
  </div>

  <div class="p-4 flex flex-col h-40 text-center">
    <div class="mb-4">
      <h3 class="font-bold text-gray-800 text-lg leading-tight line-clamp-2">${song}</h3>
      <p class="text-gray-600 text-sm line-clamp-2">${artist}</p>
    </div>
    <div class="flex justify-center gap-2 mt-auto">
      <a href="${spotifyUrl}" target="_blank" 
         class="bg-green-500 hover:bg-green-600 text-white px-4 py-2 rounded-full text-sm font-semibold transition-colors duration-200">
         Play ▶
      </a>
      <button onclick="saveTrack('${track_id}', this)" 
              class="px-4 py-2 rounded-full text-sm font-semibold transition-colors duration-200 ${isSavedClass}">
         ${isSavedText}
      </button>
          <button onclick="showPlaylistDropdown('${track_id}', this)"
            class="px-4 py-2 rounded-full text-sm font-semibold bg-purple-500 hover:bg-purple-600 text-white">
            Add to Playlist
            </button>
            <div class="playlist-dropdown hidden absolute bg-white shadow-lg rounded p-2 mt-1 z-50"></div>
    </div>
  </div>
`;
      dynamicRecommendations.appendChild(songCard);
    });
  }
function showToast(message) {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.classList.add('opacity-100');
    setTimeout(() => {
        toast.classList.remove('opacity-100');
    }, 2000);
}

  function saveTrack(track_id, btn) {
      fetch('/save_track', {
          method: 'POST',
          headers: {
              'Content-Type': 'application/json',
              'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').getAttribute('content')
          },
          body: JSON.stringify({ track_id: track_id })
      })
      .then(response => {
          if (!response.ok) throw new Error("Failed to save track");
          return response.json();
      })
      .then(data => {
          showToast(data.message);

          // Zmiana koloru przycisku na stałe
        if (data.saved) {
                btn.textContent = "Saved";
                btn.classList.remove('bg-blue-500', 'hover:bg-blue-600');
                btn.classList.add('bg-green-500', 'hover:bg-green-600');
            } else {
                btn.textContent = "Save 💾";
                btn.classList.remove('bg-green-500', 'hover:bg-green-600');
                btn.classList.add('bg-blue-500', 'hover:bg-blue-600');
        }
      })
      .catch(err => {
          console.error(err);
          showToast("Error saving track.");
      });
  }    
  function showError(message) {
        const errorDiv = document.getElementById('error');
        errorDiv.textContent = message;
        errorDiv.classList.remove('hidden');
  }

 function showPlaylistDropdown(track_id, btn) {
    // Sprawdź, czy dropdown już istnieje
    let existingDropdown = document.querySelector('.playlist-dropdown');
    if (existingDropdown) {
        existingDropdown.remove();
        // Jeśli dropdown już był pod tym samym przyciskiem, kończymy funkcję
        if (existingDropdown.dataset.trackId === track_id) {
            return;
        }
    }

    // Tworzymy nowy dropdown
    let dropdown = document.createElement('div');
    dropdown.className = 'playlist-dropdown absolute bg-white shadow-lg rounded p-2 z-50';
    dropdown.dataset.trackId = track_id; // żeby wiedzieć, do którego tracka należy
    dropdown.style.minWidth = '150px';
    document.body.appendChild(dropdown);

    // Pozycjonowanie dropdown pod przyciskiem
    const rect = btn.getBoundingClientRect();
    dropdown.style.top = `${rect.bottom + window.scrollY}px`;
    dropdown.style.left = `${rect.left + window.scrollX}px`;

    dropdown.innerHTML = 'Loading...';
    dropdown.classList.remove('hidden');

     fetch('/user_playlists')
        .then(res => res.json())
        .then(data => {
            if (!data.playlists || data.playlists.length === 0) {
                dropdown.innerHTML = '<p class="p-2 text-gray-600">No playlists found</p>';
                return;
            }

            dropdown.innerHTML = '';
            data.playlists.forEach(pl => {
                const plBtn = document.createElement('button');
                plBtn.textContent = pl.name;
                plBtn.className = 'block w-full text-left px-2 py-1 hover:bg-gray-100';
                plBtn.onclick = () => addTrackToPlaylist(track_id, pl.id, dropdown);
                dropdown.appendChild(plBtn);
            });
        });

    // Zamknięcie dropdown przy kliknięciu poza nim
    const closeDropdown = (e) => {
        if (!dropdown.contains(e.target) && e.target !== btn) {
            dropdown.remove();
            document.removeEventListener('click', closeDropdown);
        }
    };
    document.addEventListener('click', closeDropdown);
}
function addTrackToPlaylist(track_id, playlist_id, dropdown) {
    fetch('/save_track', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': document.querySelector('meta[name="csrf-token"]').getAttribute('content')
        },
        body: JSON.stringify({ track_id, playlist_id })
    })
    .then(res => res.json())
    .then(data => {
        if (data.error) {
            showToast("Error: " + data.error);
        } else {
            showToast(data.message);
            dropdown.remove(); // zamykamy dropdown
        }
    })
    .catch(err => {
        console.error(err);
        showToast("Error adding track to playlist.");
    });
}
