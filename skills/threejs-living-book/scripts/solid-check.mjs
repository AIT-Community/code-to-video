import { Box3, Vector3 } from 'three'

const MIN_THICKNESS = 1e-5

// The three world-space edge vectors preserve shear and reflections. World AABBs
// alone can give a rotated plane positive extent along all three world axes.
function minimumThickness(size, matrix, edges, cross) {
  edges[0].setFromMatrixColumn(matrix, 0).multiplyScalar(size.x)
  edges[1].setFromMatrixColumn(matrix, 1).multiplyScalar(size.y)
  edges[2].setFromMatrixColumn(matrix, 2).multiplyScalar(size.z)

  cross.crossVectors(edges[1], edges[2])
  const volume = Math.abs(edges[0].dot(cross))
  const largestFace = Math.max(
    cross.length(),
    cross.crossVectors(edges[0], edges[2]).length(),
    cross.crossVectors(edges[0], edges[1]).length(),
  )
  return largestFace > 0 ? volume / largestFace : 0
}

export function requireSolid(root, id, depth = .01) {
  if (!root) throw Error('Missing ' + id)

  let meshes = 0
  let triangles = 0
  let solids = 0
  const localSize = new Vector3()
  const edges = [new Vector3(), new Vector3(), new Vector3()]
  const cross = new Vector3()
  root.updateWorldMatrix(true, true)

  root.traverse(object => {
    if (object.isSprite || object.isPoints) throw Error(id + ' billboard')
    if (!object.isMesh) return
    meshes++

    for (const material of [object.material].flat()) {
      if (material.isShaderMaterial || material.isNodeMaterial ||
         Object.values(material).some(value => value?.isTexture)) {
        throw Error(id + ' unapproved material or texture')
      }
    }

    const geometry = object.geometry
    geometry.computeBoundingBox()
    geometry.boundingBox.getSize(localSize)
    if (Math.min(localSize.x, localSize.y, localSize.z) > MIN_THICKNESS &&
        minimumThickness(localSize, object.matrixWorld, edges, cross) > MIN_THICKNESS) {
      solids++
    }
    triangles += (geometry.index || geometry.attributes.position).count / 3
  })

  const size = new Box3().setFromObject(root).getSize(new Vector3())
  if (!solids || size.z < depth || triangles < 12) throw Error(id + ' insufficient geometry')
  return (globalThis.solidChecks ??= {})[id] = {
    meshes, triangles, solids, size: size.toArray(), textures: 0,
  }
}
