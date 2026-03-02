// @ts-nocheck
import React, { useState, useEffect } from 'react';
// @ts-ignore
import Plot from 'react-plotly.js';

const Waterfall3D = ({ paths, ticker, onComplete }) => {
    const [visibleSteps, setVisibleSteps] = useState(1);
    const steps = paths.length;
    const numPaths = paths[0].length;

    useEffect(() => {
        setVisibleSteps(1);
        const interval = setInterval(() => {
            setVisibleSteps((prev) => {
                if (prev >= steps) {
                    clearInterval(interval);
                    if (onComplete) onComplete();
                    return steps;
                }
                return prev + 1; // SLOWER growth (1 step at a time) for "Jarvis" effect
            });
        }, 40); // Deliberate, cinematic speed
        return () => clearInterval(interval);
    }, [paths, steps, onComplete]);

    // Transform paths for Plotly 3D lines
    const data = [];
    const steps_count = visibleSteps;
    const visualDensity = 300; // Optimal density for 5k bundle

    // Color scale for "Rainbow Bundle" effect
    const colors = [
        '#58a6ff', '#3fb950', '#d29922', '#f85149', '#ba49ff', '#ff7b72', '#ffa657', '#7ee787'
    ];

    for (let p = 0; p < numPaths; p += Math.max(1, Math.floor(numPaths / visualDensity))) {
        data.push({
            type: 'scatter3d',
            mode: 'lines',
            // Flip X to start from the right: steps - i
            x: Array.from({ length: steps_count }, (_, i) => steps - i),
            y: Array.from({ length: steps_count }, () => p),
            z: paths.slice(0, steps_count).map(step => step[p]),
            line: {
                width: 1.8,
                color: colors[p % colors.length], // Rainbow bundle effect
                opacity: 0.6
            },
            showlegend: false,
            hoverinfo: 'none'
        });
    }

    return (
        <div className="holographic-grid" style={{ width: '100%', height: '100%', position: 'relative' }}>
            <div className="scanline"></div>
            <Plot
                data={data}
                layout={{
                    autosize: true,
                    margin: { l: 0, r: 0, b: 0, t: 0 },
                    scene: {
                        // Markings restored as requested
                        xaxis: { title: 'Time (T-Minus)', color: '#58a6ff', gridcolor: '#30363d', showbackground: false, range: [0, steps] },
                        yaxis: { title: 'Datalink Streams', color: '#58a6ff', gridcolor: '#30363d', showbackground: false, range: [0, numPaths] },
                        zaxis: { title: 'Valuation ($)', color: '#58a6ff', gridcolor: '#30363d', showbackground: false },
                        bgcolor: 'rgba(0,0,0,0)',
                        aspectmode: 'manual',
                        aspectratio: { x: 3.5, y: 1.5, z: 1.2 },
                        camera: {
                            // Low-angle SIDE PROFILE view restored
                            eye: { x: 1.6, y: 3.2, z: 0.4 },
                            center: { x: -0.4, y: 0, z: -0.1 },
                            up: { x: 0, y: 0, z: 1 }
                        }
                    },
                    paper_bgcolor: 'rgba(0,0,0,0)',
                    plot_bgcolor: 'rgba(0,0,0,0)',
                }}
                config={{ responsive: true, displayModeBar: false }}
                style={{ width: '100%', height: '100%' }}
            />
        </div>
    );
};

export default Waterfall3D;
