"""Small read-only NetCDF3 classic/64-bit-offset reader for local CROCO output."""

import mmap
import struct
from pathlib import Path

import numpy as np


TYPES = {1: ('i1', 1), 2: ('S1', 1), 3: ('>i2', 2), 4: ('>i4', 4), 5: ('>f4', 4), 6: ('>f8', 8)}


class NetCDF3:
    def __init__(self, filename):
        self.filename = Path(filename)
        self.file = self.filename.open('rb')
        self.mm = mmap.mmap(self.file.fileno(), 0, access=mmap.ACCESS_READ)
        self.pos = 0
        magic = self.read(4)
        if magic not in (b'CDF\x01', b'CDF\x02'):
            raise ValueError(f'Formato NetCDF3 no reconocido: {magic!r}')
        self.version = magic[-1]
        self.numrecs = self.u32()
        self.dimensions = self.dim_list()
        self.attributes = self.attr_list()
        self.variables = self.var_list()
        self.record_size = sum(v['vsize'] for v in self.variables.values() if v['record'])

    def read(self, size):
        result = self.mm[self.pos:self.pos + size]
        self.pos += size
        return result

    def u32(self):
        return struct.unpack('>I', self.read(4))[0]

    def u64(self):
        return struct.unpack('>Q', self.read(8))[0]

    def name(self):
        n = self.u32()
        data = self.read(n)
        self.pos += (-n) % 4
        return data.decode('utf-8', errors='replace')

    def list_head(self, expected):
        tag = self.u32()
        count = self.u32()
        if tag == 0 and count == 0:
            return 0
        if tag != expected:
            raise ValueError(f'Etiqueta de encabezado inesperada: {tag}, se esperaba {expected}')
        return count

    def dim_list(self):
        return [(self.name(), self.u32()) for _ in range(self.list_head(10))]

    def attr_list(self):
        out = {}
        for _ in range(self.list_head(12)):
            name = self.name()
            xtype = self.u32()
            count = self.u32()
            dtype, size = TYPES[xtype]
            data = self.read(count * size)
            self.pos += (-(count * size)) % 4
            if xtype == 2:
                value = data.decode('utf-8', errors='replace').rstrip('\x00')
            else:
                value = np.frombuffer(data, dtype=dtype).copy()
                if count == 1:
                    value = value.item()
            out[name] = value
        return out

    def var_list(self):
        out = {}
        for _ in range(self.list_head(11)):
            name = self.name()
            dimids = [self.u32() for _ in range(self.u32())]
            attrs = self.attr_list()
            xtype = self.u32()
            vsize = self.u32()
            begin = self.u64() if self.version == 2 else self.u32()
            dims = [self.dimensions[i] for i in dimids]
            record = bool(dims and dims[0][1] == 0)
            shape = tuple(self.numrecs if size == 0 else size for _, size in dims)
            out[name] = dict(dimensions=tuple(n for n, _ in dims), shape=shape, attrs=attrs,
                             dtype=TYPES[xtype][0], vsize=vsize, begin=begin, record=record)
        return out

    def array(self, name, record=None):
        v = self.variables[name]
        shape = v['shape']
        dtype = np.dtype(v['dtype'])
        if v['record']:
            if record is None:
                return np.stack([self.array(name, i) for i in range(self.numrecs)])
            offset = v['begin'] + record * self.record_size
            return np.ndarray(shape[1:], dtype=dtype, buffer=self.mm, offset=offset).copy()
        return np.ndarray(shape, dtype=dtype, buffer=self.mm, offset=v['begin']).copy()

    def close(self):
        self.mm.close()
        self.file.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

