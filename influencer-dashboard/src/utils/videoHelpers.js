// Video helper utilities
export const testVideoUrl = async (url) => {
  try {
    console.log(`Testing video URL: ${url}`);
    
    // Test 1: HEAD request
    const headResponse = await fetch(url, { method: 'HEAD' });
    const headResult = {
      ok: headResponse.ok,
      status: headResponse.status,
      statusText: headResponse.statusText,
      headers: {
        'content-type': headResponse.headers.get('content-type'),
        'content-length': headResponse.headers.get('content-length'),
        'accept-ranges': headResponse.headers.get('accept-ranges'),
        'access-control-allow-origin': headResponse.headers.get('access-control-allow-origin'),
      }
    };
    
    console.log('HEAD result:', headResult);
    
    // Test 2: Try to fetch first bytes
    if (headResponse.ok) {
      try {
        const rangeResponse = await fetch(url, {
          headers: { 'Range': 'bytes=0-511' } // First 512 bytes
        });
        
        headResult.rangeSupported = rangeResponse.status === 206;
        headResult.rangeTest = {
          ok: rangeResponse.ok,
          status: rangeResponse.status,
          hasData: !!(await rangeResponse.arrayBuffer()).byteLength
        };
      } catch (rangeError) {
        console.log('Range test failed:', rangeError);
      }
    }
    
    return headResult;
  } catch (error) {
    console.error('Video test error:', error);
    return {
      ok: false,
      error: error.message
    };
  }
};

export const createVideoElement = (videoId, url) => {
  const video = document.createElement('video');
  video.id = `video-${videoId}`;
  video.src = url;
  video.controls = true;
  video.preload = 'metadata';
  video.style.width = '300px';
  video.style.maxWidth = '100%';
  video.style.borderRadius = '8px';
  video.style.backgroundColor = '#000';
  
  // Add error event listener
  video.onerror = (e) => {
    console.error(`Video element error for ${videoId}:`, {
      error: video.error,
      src: video.src,
      networkState: video.networkState,
      readyState: video.readyState
    });
  };
  
  video.onloadeddata = () => {
    console.log(`Video ${videoId} loaded successfully`);
    console.log(`Duration: ${video.duration}s, Size: ${video.videoWidth}x${video.videoHeight}`);
  };
  
  return video;
};