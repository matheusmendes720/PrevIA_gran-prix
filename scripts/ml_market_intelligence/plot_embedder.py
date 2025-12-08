"""
Plot Embedder
Converts PNG plot files to base64-encoded strings for embedding in markdown reports
"""
from pathlib import Path
from typing import Optional
import base64


class PlotEmbedder:
    """Embed plots as base64-encoded images in markdown"""
    
    def __init__(self):
        self.supported_formats = ['.png', '.jpg', '.jpeg']
    
    def embed_plot(self, plot_path: Path, optimize: bool = False) -> str:
        """
        Convert plot image to base64-encoded string
        
        Args:
            plot_path: Path to plot image file
            optimize: Whether to optimize image size (future enhancement)
        
        Returns:
            Base64-encoded string of the image
        """
        if not plot_path.exists():
            raise FileNotFoundError(f"Plot file not found: {plot_path}")
        
        if plot_path.suffix.lower() not in self.supported_formats:
            raise ValueError(f"Unsupported image format: {plot_path.suffix}")
        
        with open(plot_path, 'rb') as f:
            image_data = f.read()
        
        # Convert to base64
        base64_string = base64.b64encode(image_data).decode('utf-8')
        
        return base64_string
    
    def embed_plot_with_caption(self, 
                                plot_path: Path, 
                                caption: str = "",
                                alt_text: str = "") -> str:
        """
        Embed plot with markdown caption and alt text
        
        Args:
            plot_path: Path to plot image file
            caption: Caption text to display below image
            alt_text: Alt text for accessibility
        
        Returns:
            Markdown-formatted image with caption
        """
        base64_string = self.embed_plot(plot_path)
        
        if not alt_text:
            alt_text = plot_path.stem.replace('_', ' ').title()
        
        markdown = f"![{alt_text}](data:image/png;base64,{base64_string})"
        
        if caption:
            markdown += f"\n\n*{caption}*"
        
        return markdown
    
    def get_plot_info(self, plot_path: Path) -> dict:
        """
        Get information about a plot file
        
        Returns:
            Dictionary with plot metadata
        """
        if not plot_path.exists():
            return {}
        
        stat = plot_path.stat()
        
        return {
            'filename': plot_path.name,
            'stem': plot_path.stem,
            'size_bytes': stat.st_size,
            'size_kb': round(stat.st_size / 1024, 2),
            'size_mb': round(stat.st_size / (1024 * 1024), 2),
            'format': plot_path.suffix.lower()
        }
    
    def find_plots_in_directory(self, directory: Path, pattern: str = "*.png") -> list:
        """
        Find all plot files in a directory
        
        Args:
            directory: Directory to search
            pattern: File pattern to match (default: *.png)
        
        Returns:
            List of Path objects for matching plot files
        """
        if not directory.exists():
            return []
        
        return list(directory.glob(pattern))
    
    def embed_multiple_plots(self, plot_paths: list, captions: Optional[dict] = None) -> str:
        """
        Embed multiple plots in a markdown section
        
        Args:
            plot_paths: List of Path objects to plot files
            captions: Optional dictionary mapping plot paths to captions
        
        Returns:
            Markdown-formatted string with all embedded plots
        """
        if captions is None:
            captions = {}
        
        markdown_sections = []
        
        for plot_path in plot_paths:
            caption = captions.get(plot_path, "")
            alt_text = plot_path.stem.replace('_', ' ').title()
            
            markdown_sections.append(
                self.embed_plot_with_caption(plot_path, caption, alt_text)
            )
        
        return "\n\n".join(markdown_sections)
    
    def create_plot_gallery(self, 
                           plot_paths: list, 
                           title: str = "Visualizations",
                           captions: Optional[dict] = None) -> str:
        """
        Create a formatted plot gallery section
        
        Args:
            plot_paths: List of Path objects to plot files
            title: Section title
            captions: Optional dictionary mapping plot paths to captions
        
        Returns:
            Markdown-formatted gallery section
        """
        gallery = [f"## {title}", ""]
        
        for i, plot_path in enumerate(plot_paths, 1):
            caption = captions.get(plot_path, "") if captions else ""
            alt_text = plot_path.stem.replace('_', ' ').title()
            
            gallery.append(f"### {i}. {alt_text}")
            gallery.append("")
            gallery.append(self.embed_plot_with_caption(plot_path, caption, alt_text))
            gallery.append("")
        
        return "\n".join(gallery)



