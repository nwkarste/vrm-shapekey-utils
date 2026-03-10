# VRM Shapekey Utils

A set of utilities to speed up vrm shapekey workflow in blender. Compatible with blender >=5.0

## Description

### Shapekey Util menu
* Add 52 arkit shapekeys 
* Map shapekeys to vrm blendshapes - Used with the VRM Add-on. Makes the 52 arkit blendshapes on the vrm menu and links them to the shapekeys.
* Reset selected vertices to basis in all blendshapes. Use the "lock shapekey" check to disable changing specific blendshapes.

### Shapekey context menu
* Copy and mirror - duplicate, mirror, and rename shapekey with Left->Right or vice versa
* Symmetrize the shapekey - Requires Basis to be symmetric. Use last action menu (F9) to symmetrize opposite direction


## Getting Started

### Dependencies

* Blender 5.0 or greater
* VRM format plugin 3.17.9
* fake-bpy-module for development

### Installing

* Download zip of the project
* In Blender. Edit > Preferences > Add-ons > Install from disk > Select shapekey-utils.zip

## Authors

Nathan Karsten

## Version History

* 0.1.0
    * Initial Release

## License

This project is licensed under the MIT License - see the LICENSE.md file for details

## Acknowledgments

Inspiration, code snippets, etc.
* [Hollowpixels](https://github.com/Hollowpixels/blenderaddons)
