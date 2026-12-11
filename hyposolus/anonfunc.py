import ast
import codecs
import tokenize
import io

class AnonFuncTransformer(ast.NodeTransformer):
    def visit_Assign(self, node):
        if isinstance(node.value, ast.FunctionDef):
            func_def = node.value
            target = node.targets[0]

            # Ensure function has a name if missing
            if not func_def.name:
                func_def.name = "__anonymous_function"

            # Wrap function with decorator
            new_decorator = ast.Lambda(
                args=ast.arguments(posonlyargs=[], args=[ast.arg(arg="f", annotation=None)], vararg=None, kwonlyargs=[], kw_defaults=[], kwarg=None, defaults=[]),
                body=ast.Call(
                    func=ast.Name(id="setattr", ctx=ast.Load()),
                    args=[target, ast.Name(id="f", ctx=ast.Load())],
                    keywords=[]
                )
            )

            func_def.decorator_list.insert(0, new_decorator)
            return [func_def]  # Replace assignment with function definition
        return node


def transform_code(source):
    tree = ast.parse(source)
    transformer = AnonFuncTransformer()
    new_tree = transformer.visit(tree)
    ast.fix_missing_locations(new_tree)
    return compile(new_tree, "<anonfunc>", "exec")


def anonfunc_encode(input_str, errors='strict'):
    # Tokenize input and handle encoding
    transformed_code = transform_code(input_str)
    return transformed_code, len(input_str)


def anonfunc_decode(input_bytes, errors='strict'):
    return input_bytes.decode('utf-8'), len(input_bytes)


class AnonFuncCodec(codecs.Codec):
    def encode(self, input, errors='strict'):
        return anonfunc_encode(input, errors)

    def decode(self, input, errors='strict'):
        return anonfunc_decode(input, errors)


class AnonFuncStreamReader(AnonFuncCodec, codecs.StreamReader):
    pass


class AnonFuncStreamWriter(AnonFuncCodec, codecs.StreamWriter):
    pass


def anonfunc_search_function(encoding_name):
    if encoding_name == "anonfunc":
        return codecs.CodecInfo(
            name='anonfunc',
            encode=anonfunc_encode,
            decode=anonfunc_decode,
            incrementalencoder=None,
            incrementaldecoder=None,
            streamreader=AnonFuncStreamReader,
            streamwriter=AnonFuncStreamWriter,
        )
    return None

codecs.register(anonfunc_search_function)